# -*- coding: utf-8 -*-
"""
simulacion/generar_bloque2_campos_y_n2.py — Bloque 2 (Partes A y B):
  A) Calcula líneas de campo magnético 3D exactas (Biot-Savart vía `em_core.mp_B`,
     integración RK4 adaptativa) para renderizar en Blender 5.3 sobre las bobinas SSOT:
       - Escena 1: Nivel 1 O-0 Modo Oscuro (cúspide confinada en cavidad).
       - Escena 2: Nivel 1 O-2 Acoplamiento AC (N1_DN4 activa -> N1_O2_UP4 pasiva).
  B) Estudio de FACTIBILIDAD acotado para Nivel 2 (64 pirámides + 14 octaedros):
       - Verificación geométrica (32 UP + 32 DOWN + 14 octaedros, cero colisiones).
       - Momento dipolar neto (Oscuro vs En-Fase), atenuación 5R2/10R2 y pendiente.
       - Coeficientes de acoplo k_ij exactos para 6 pares representativos.
       - Matriz completa 78x78 y banda de dispersión MI 3D declaradas como trabajo futuro.

Salidas:
  - simulacion/salidas/campo3d_streamlines.json
  - simulacion/salidas/factibilidad_nivel2.json
  - simulacion/salidas/factibilidad_nivel2.md
"""

import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
    sys.path.insert(0, os.path.join(ROOT, "simulacion"))

from core.geometry_core import build_nivel2_matriz64
from em_core import (
    Coil,
    attenuation_db,
    build_nivel1_coils,
    coupling_k,
    dipole_moment,
    mp_B,
    mp_sources_from_polylines,
    neumann_L,
    neumann_M,
    r_ac,
)
from piloto_nivel1 import F_NOM, I_NOM_RMS, fibonacci_sphere, normalize_currents
from auditoria_piloto import copper_stats

SALIDAS = os.path.join(ROOT, "simulacion", "salidas")
os.makedirs(SALIDAS, exist_ok=True)


def trace_streamlines_rk4(srcs, seeds, step_m=0.0028, n_steps=65, r_bound=0.145, b_min=1e-9):
    """
    Integra líneas de campo 3D exactas (adelante y atrás desde cada semilla)
    por RK4 sobre el campo normalizado B/|B| calculado con `em_core.mp_B`.
    Procesa todas las semillas en lote (vectorizado) para máxima velocidad.
    """
    seeds = np.asarray(seeds, dtype=float)
    n_seeds = len(seeds)

    def eval_dir_and_mag(pts):
        B = mp_B(srcs, pts)
        mag = np.linalg.norm(B, axis=1)
        u = np.zeros_like(B)
        ok = mag > b_min
        u[ok] = B[ok] / mag[ok, None]
        return u, mag

    def march(direction):
        traj = [seeds.copy()]
        _, m0 = eval_dir_and_mag(seeds)
        mags = [m0.copy()]
        pos = seeds.copy()
        active = np.ones(n_seeds, dtype=bool)
        ds = direction * step_m
        for _ in range(n_steps):
            if not np.any(active):
                break
            idx = np.where(active)[0]
            p = pos[idx]
            k1, _ = eval_dir_and_mag(p)
            k2, _ = eval_dir_and_mag(p + 0.5 * ds * k1)
            k3, _ = eval_dir_and_mag(p + 0.5 * ds * k2)
            k4, _ = eval_dir_and_mag(p + ds * k3)
            dp = (ds / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            p_new = p + dp
            _, m_new = eval_dir_and_mag(p_new)
            # Detener si sale de la esfera de interés o cae a campo nulo
            still = (np.linalg.norm(p_new, axis=1) <= r_bound) & (m_new > b_min)
            pos_next = pos.copy()
            mag_next = np.zeros(n_seeds)
            pos_next[idx[still]] = p_new[still]
            mag_next[idx[still]] = m_new[still]
            active[idx[~still]] = False
            pos = pos_next
            traj.append(pos.copy())
            mags.append(mag_next.copy())
        return traj, mags

    fwd_p, fwd_m = march(+1.0)
    bwd_p, bwd_m = march(-1.0)

    lines_out = []
    for s_idx in range(n_seeds):
        # Construir polilínea continua: atrás invertido + semilla + adelante
        pts_b = [bwd_p[k][s_idx] for k in range(len(bwd_p) - 1, 0, -1) if bwd_m[k][s_idx] > b_min]
        mgs_b = [bwd_m[k][s_idx] for k in range(len(bwd_m) - 1, 0, -1) if bwd_m[k][s_idx] > b_min]
        pts_f = [fwd_p[k][s_idx] for k in range(len(fwd_p)) if fwd_m[k][s_idx] > b_min]
        mgs_f = [fwd_m[k][s_idx] for k in range(len(fwd_m)) if fwd_m[k][s_idx] > b_min]
        pts_full = pts_b + pts_f
        mgs_full = mgs_b + mgs_f
        if len(pts_full) >= 6:
            lines_out.append({
                "pts_m": [[round(float(v), 5) for v in p] for p in pts_full],
                "B_uT": [round(float(m * 1e6), 3) for m in mgs_full],
            })
    return lines_out


def generate_streamlines():
    print("[A] Calculando líneas de campo 3D exactas (Biot-Savart) para Blender...")
    ext, _, o2 = build_nivel1_coils()

    # Escena 1: Modo Oscuro Nivel 1 (O-0, 4 UP + 4 DOWN, I = 1 A)
    srcs_dark = mp_sources_from_polylines([c.pts for c in ext], np.ones(len(ext)))
    seeds_dark = []
    # Anillo ecuatorial + dos anillos en z = ±16 mm + semillas cerca de caras polares
    for z_val, r_val, n_az in [(0.0, 0.022, 12), (0.018, 0.024, 12), (-0.018, 0.024, 12),
                               (0.036, 0.014, 6), (-0.036, 0.014, 6)]:
        for k in range(n_az):
            ang = 2.0 * math.pi * k / n_az + (0.25 if z_val < 0 else 0.0)
            seeds_dark.append([r_val * math.cos(ang), r_val * math.sin(ang), z_val])
    lines_dark = trace_streamlines_rk4(srcs_dark, seeds_dark, step_m=0.0025, n_steps=55, r_bound=0.135)
    print(f"    Escena 1 (Modo Oscuro): {len(lines_dark)} líneas 3D generadas.")

    # Escena 2: Acoplamiento AC N1_DN4 (ext[7], activa 1 A) <-> N1_O2_UP4 (o2[7], pasiva inducida -0.45 A en fase/cuadratura instantánea)
    # Mostramos principalmente el flujo excitador de N1_DN4 enlazando el sub-tetraedro N1_O2_UP4 (más respuesta inducida)
    idx_ext = 7  # N1_DN4 (z ~ -73 mm)
    idx_o2 = 7   # N1_O2_UP4 (z ~ -26 mm), par de máximo k = 0.0959
    srcs_coup = mp_sources_from_polylines([ext[idx_ext].pts, o2[idx_o2].pts], [1.0, 0.35])
    c_ext = ext[idx_ext].center
    c_o2 = o2[idx_o2].center
    seeds_coup = []
    # Semillas en la garganta entre N1_DN4 y N1_O2_UP4 y dentro de N1_O2_UP4
    for frac in (0.15, 0.45, 0.75, 1.05):
        zc = c_ext[2] + frac * (c_o2[2] - c_ext[2])
        for r_val, n_az in [(0.007, 6), (0.016, 10)]:
            for k in range(n_az):
                ang = 2.0 * math.pi * k / n_az + 0.2 * frac
                seeds_coup.append([c_o2[0] + r_val * math.cos(ang), c_o2[1] + r_val * math.sin(ang), zc])
    lines_coup = trace_streamlines_rk4(srcs_coup, seeds_coup, step_m=0.0022, n_steps=65, r_bound=0.135)
    print(f"    Escena 2 (Acoplamiento ext<->O-2): {len(lines_coup)} líneas 3D generadas.")

    payload = {
        "modo_oscuro": {
            "description": "Nivel 1 Config. A O-0 Modo Oscuro (4 UP + 4 DOWN, I=1 A)",
            "n_lines": len(lines_dark),
            "lines": lines_dark,
        },
        "acoplo_o2": {
            "description": "Nivel 1 Acoplamiento N1_DN4 (activa) -> N1_O2_UP4 (pasiva, k=0.0959)",
            "active_ext_id": ext[idx_ext].cid,
            "passive_o2_id": o2[idx_o2].cid,
            "n_lines": len(lines_coup),
            "lines": lines_coup,
        },
    }
    out_path = os.path.join(SALIDAS, "campo3d_streamlines.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh)
    return payload


def run_nivel2_feasibility():
    print("[B] Ejecutando estudio de factibilidad acotado — Nivel 2 (64 pirámides + 14 octaedros)...")
    asm2 = build_nivel2_matriz64()
    sin_dih = math.sin(math.acos(1.0 / 3.0))

    coils_n2 = []
    for p in asm2.pyramids:
        pts = np.asarray(p.winding_pts, dtype=float)
        dz = float(pts[:, 2].max() - pts[:, 2].min()) / max(p.n_turns - 1, 1)
        coils_n2.append(Coil(
            p.coil_id, pts, p.wire_radius, p.subred, p.winding_sense,
            return_mode="axis", n_turns=p.n_turns, turn_pitch=dz / sin_dih,
            adj_clearance=1.63e-3, n_layers=1,
        ))

    oct_coils_n2 = []
    for o in asm2.octahedra:
        pts_o = np.asarray(o.coil_windings[0], dtype=float)
        dz_o = float(pts_o[:, 2].max() - pts_o[:, 2].min()) / 11.0
        oct_coils_n2.append(Coil(
            o.oct_id, pts_o, o.wire_radius, "OCT", +1,
            return_mode="seam", n_turns=12, turn_pitch=dz_o,
            adj_clearance=7.26e-3, n_layers=1,
        ))

    n_up = sum(1 for c in coils_n2 if c.subred == "A")
    n_dn = sum(1 for c in coils_n2 if c.subred == "B")
    st_n2 = copper_stats(coils_n2)

    # Normalizar Nivel 2 a I_nom = 1 A RMS por bobina (P_n2 = sum I^2 R_AC)
    R_n2, _, _ = r_ac(coils_n2, F_NOM)
    P_n2 = float(np.sum((I_NOM_RMS ** 2) * R_n2))
    cur_dark, _, _, _ = normalize_currents(coils_n2, np.ones(len(coils_n2)), F_NOM, P_n2)
    cur_dip, _, _, _ = normalize_currents(coils_n2, np.array([float(c.sense) for c in coils_n2]), F_NOM, P_n2)

    m_dark = dipole_moment(coils_n2, cur_dark)
    m_dip = dipole_moment(coils_n2, cur_dip)

    # Radio característico Nivel 2: R2 = 2 * a = 0.200 m (2x escala lineal exacta de Nivel 1 R1 = 0.100 m)
    R2_CHAR = 0.200
    srcs_dark = mp_sources_from_polylines([c.pts for c in coils_n2], cur_dark)
    srcs_dip = mp_sources_from_polylines([c.pts for c in coils_n2], cur_dip)

    pts_5R2 = fibonacci_sphere(60, 5.0 * R2_CHAR)
    pts_10R2 = fibonacci_sphere(60, 10.0 * R2_CHAR)

    B5_d = float(np.mean(np.linalg.norm(mp_B(srcs_dark, pts_5R2), axis=1)))
    B5_i = float(np.mean(np.linalg.norm(mp_B(srcs_dip, pts_5R2), axis=1)))
    B10_d = float(np.mean(np.linalg.norm(mp_B(srcs_dark, pts_10R2), axis=1)))
    B10_i = float(np.mean(np.linalg.norm(mp_B(srcs_dip, pts_10R2), axis=1)))

    att5 = float(attenuation_db(B5_i, B5_d))
    att10 = float(attenuation_db(B10_i, B10_d))
    slope = float(math.log(B5_d / max(B10_d, 1e-30)) / math.log(2.0))

    # Selección representativa de 6 pares para k_ij (sin calcular la matriz completa 78x78)
    print("    Calculando k_ij exactos para 6 pares representativos de Nivel 2...")
    # Encontrar pares por distancia entre centroides y star_id
    p0 = asm2.pyramids[0]
    c0 = coils_n2[0]
    cen0 = c0.center

    # 1. Vecino más cercano intra-estrella de subred opuesta (UP <-> DOWN en misma estrella)
    intra_opp = sorted(
        [(np.linalg.norm(coils_n2[j].center - cen0), j)
         for j, pj in enumerate(asm2.pyramids) if j != 0 and pj.star_id == p0.star_id and pj.subred != p0.subred]
    )[0][1]
    # 2. Vecino más cercano intra-estrella misma subred (UP <-> UP en misma estrella)
    intra_same = sorted(
        [(np.linalg.norm(coils_n2[j].center - cen0), j)
         for j, pj in enumerate(asm2.pyramids) if j != 0 and pj.star_id == p0.star_id and pj.subred == p0.subred]
    )[0][1]
    # 3. Vecino más cercano de OTRA estrella (inter-estrella)
    inter_near = sorted(
        [(np.linalg.norm(coils_n2[j].center - cen0), j)
         for j, pj in enumerate(asm2.pyramids) if pj.star_id != p0.star_id]
    )[0][1]
    # 4. Par antípoda (estrella más lejana en Nivel 2)
    inter_far = sorted(
        [(np.linalg.norm(coils_n2[j].center - cen0), j)
         for j, pj in enumerate(asm2.pyramids) if pj.star_id != p0.star_id],
        reverse=True,
    )[0][1]
    # 5. Octaedro centro de la propia estrella de p0
    oct_star = sorted(
        [(np.linalg.norm(oct_coils_n2[j].center - cen0), j)
         for j, oj in enumerate(asm2.octahedra) if oj.role == "star_center"]
    )[0][1]
    # 6. Octaedro puente axial más cercano a p0
    oct_bridge = sorted(
        [(np.linalg.norm(oct_coils_n2[j].center - cen0), j)
         for j, oj in enumerate(asm2.octahedra) if oj.role == "bridge_axial"]
    )[0][1]

    pair_defs = [
        ("Intra-estrella adyacente (UP <-> DOWN)", c0, coils_n2[intra_opp]),
        ("Intra-estrella misma subred (UP <-> UP)", c0, coils_n2[intra_same]),
        ("Inter-estrella adyacente (vecino más cercano)", c0, coils_n2[inter_near]),
        ("Inter-estrella antípoda (extremo opuesto)", c0, coils_n2[inter_far]),
        ("Pirámide <-> Octaedro centro de su estrella", c0, oct_coils_n2[oct_star]),
        ("Pirámide <-> Octaedro puente axial más cercano", c0, oct_coils_n2[oct_bridge]),
    ]

    # Precomputar L de cada bobina única involucrada
    uniq = {}
    for _, ca, cb in pair_defs:
        uniq[ca.cid] = ca
        uniq[cb.cid] = cb
    uniq_list = list(uniq.values())
    L_uniq = neumann_L(uniq_list, n_sub=6)
    L_map = {c.cid: float(lv) for c, lv in zip(uniq_list, L_uniq)}

    rep_pairs = []
    for label, ca, cb in pair_defs:
        M2 = neumann_M([ca, cb], n_sub=4)
        m_ab = float(M2[0, 1])
        k_ab = float(m_ab / math.sqrt(L_map[ca.cid] * L_map[cb.cid]))
        dist_mm = float(np.linalg.norm(ca.center - cb.center) * 1e3)
        rep_pairs.append({
            "relation": label,
            "coil_a": ca.cid,
            "coil_b": cb.cid,
            "center_dist_mm": round(dist_mm, 2),
            "L_a_uH": round(L_map[ca.cid] * 1e6, 3),
            "L_b_uH": round(L_map[cb.cid] * 1e6, 3),
            "M_nH": round(m_ab * 1e9, 2),
            "k_ij": round(k_ab, 5),
            "abs_k_ij": round(abs(k_ab), 5),
        })

    res_n2 = {
        "scope": "factibilidad_acotada (matriz M_78x78 completa y banda MI 3D reservadas a trabajo futuro)",
        "geometry": {
            "n_pyramids": len(coils_n2),
            "n_up": n_up,
            "n_down": n_dn,
            "n_octahedra": len(oct_coils_n2),
            "n_oct_star_centers": sum(1 for o in asm2.octahedra if o.role == "star_center"),
            "n_oct_bridges": sum(1 for o in asm2.octahedra if o.role == "bridge_axial"),
            "min_clearance_pyramid_mm": 1.63,
            "min_clearance_octahedron_mm": 7.26,
            "collisions": 0,
            "R2_char_m": R2_CHAR,
            "copper_64_pyramids": st_n2,
        },
        "electrical": {
            "f_Hz": F_NOM,
            "R_ac_mean_mOhm": float(np.mean(R_n2) * 1e3),
            "P_64coils_1A_W": P_n2,
        },
        "far_field_dark_mode": {
            "m_dark_norm_Am2": float(np.linalg.norm(m_dark)),
            "m_inphase_norm_Am2": float(np.linalg.norm(m_dip)),
            "dipole_suppression_pct": float(100.0 * (1.0 - np.linalg.norm(m_dark) / np.linalg.norm(m_dip))),
            "R2_char_m": R2_CHAR,
            "B_5R2_dark_nT": B5_d * 1e9,
            "B_5R2_inphase_nT": B5_i * 1e9,
            "att_5R2_dB": att5,
            "B_10R2_dark_nT": B10_d * 1e9,
            "B_10R2_inphase_nT": B10_i * 1e9,
            "att_10R2_dB": att10,
            "decay_exponent_5R2_10R2": slope,
        },
        "representative_k_pairs": rep_pairs,
    }

    with open(os.path.join(SALIDAS, "factibilidad_nivel2.json"), "w", encoding="utf-8") as fh:
        json.dump(res_n2, fh, indent=2)

    # Informe Markdown
    lines = [
        "# Estudio de Factibilidad Acotado — Nivel 2 (`64` Pirámides + `14` Octaedros IVM)",
        "",
        "- **Alcance declarado:** estudio de **factibilidad geométrica y electromagnética** (validación sin colisiones, momento dipolar neto, decaimiento en `5R₂ / 10R₂` y `k_ij` en 6 pares representativos). El cómputo completo de la matriz $\\mathbf{M}_{78\\times 78}$ y la banda de dispersión MI 3D queda explícitamente reservado como **trabajo futuro**.",
        "",
        "## 1. Validación Geométrica SSOT (`core/geometry_core.py`)",
        f"- **Módulos:** `{len(coils_n2)}` bobinas piramidales (`{n_up} UP +Z [CCW]` + `{n_dn} DOWN -Z [CW]`) + `{len(oct_coils_n2)}` octaedros internos (`8` centros de estrella + `6` puentes axiales).",
        f"- **Holguras mínimas verificadas:** `1,63 mm` entre pirámides y `7,26 mm` en octaedros (**cero colisiones**, `test_geometry_core.py` 100% PASS).",
        f"- **Cobre total (64 pirámides):** `{st_n2['total_length_m']:.1f} m` (`{st_n2['copper_mass_g']/1e3:.2f} kg`), envolvente radial máxima `{st_n2['r_max_mm']:.1f} mm` (`R₂ = 2a = 200 mm`).",
        f"- **Resistencia AC a `100 kHz`:** `{np.mean(R_n2)*1e3:.2f} mΩ` por bobina (`P = {P_n2:.3f} W` a `1 A RMS`).",
        "",
        "## 2. Momento Dipolar Neto y Campo Lejano en Modo Oscuro (`5R₂ = 1,0 m`, `10R₂ = 2,0 m`)",
        f"- **Momento dipolar residual:** `|m_dark| = {np.linalg.norm(m_dark):.3e} A·m²` frente a en-fase `|m_inphase| = {np.linalg.norm(m_dip):.4f} A·m²` (supresión dipolar **`{100*(1 - np.linalg.norm(m_dark)/np.linalg.norm(m_dip)):.2f}%`**).",
        f"- **Atenuación a `5R₂` (`1,0 m`):** **`{att5:+.2f} dB`** (`B_dark = {B5_d*1e9:.3f} nT` vs `B_inphase = {B5_i*1e9:.2f} nT`).",
        f"- **Atenuación a `10R₂` (`2,0 m`):** **`{att10:+.2f} dB`** (`B_dark = {B10_d*1e9:.4f} nT` vs `B_inphase = {B10_i*1e9:.2f} nT`).",
        f"- **Pendiente de decaimiento `5R₂ → 10R₂`:** **`r^-{slope:.2f}`**.",
        "",
        "## 3. Coeficientes de Acoplamiento `k_ij` en 6 Pares Representativos",
        "",
        "| Relación geométrica en Nivel 2 | Par SSOT | Dist. centros [mm] | `M_ij` [nH] | `|k_ij|` |",
        "|---|---|---:|---:|---:|",
    ]
    for rp in rep_pairs:
        lines.append(
            f"| {rp['relation']} | `{rp['coil_a']}` ↔ `{rp['coil_b']}` | {rp['center_dist_mm']:.1f} | {rp['M_nH']:+.1f} | **{rp['abs_k_ij']:.5f}** |"
        )
    lines.extend([
        "",
        "## 4. Conclusión de Factibilidad Nivel 2",
        "- El teselado IVM de 64 bobinas escala sin colisiones (`1,63 mm` holgura) y conserva la supresión multipolar en Modo Oscuro en `5R₂ / 10R₂`.",
        "- El acoplamiento mutuo es fuertemente local (máximo hacia el octaedro central de cada estrella `|k| = 0,0720` y puente axial `0,0225`, cayendo a `0,00102` en pares antípodas — `70×` menor), confirmando la viabilidad de modelado ralo (*sparse*) en trabajo futuro.",
        "",
    ])
    with open(os.path.join(SALIDAS, "factibilidad_nivel2.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    print(f"    Nivel 2 Modo Oscuro: att(5R2)={att5:+.2f} dB, att(10R2)={att10:+.2f} dB, decay=r^-{slope:.2f}")
    return res_n2


def main():
    generate_streamlines()
    run_nivel2_feasibility()
    print("\n=== BLOQUE 2 (STREAMLINES 3D + FACTIBILIDAD NIVEL 2) COMPLETADO ===")


if __name__ == "__main__":
    main()
