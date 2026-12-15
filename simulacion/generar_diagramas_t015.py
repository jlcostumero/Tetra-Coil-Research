# -*- coding: utf-8 -*-
"""
simulacion/generar_diagramas_t015.py — Bloque 1 (T-015):
Diagramas vectoriales SVG + PDF (+ PNG) generados EXCLUSIVAMENTE desde
`core/geometry_core.py` (SSOT):
  1. `fig_t015_vistas_ortogonales.{svg,pdf,png}`:
     Planta XY, Alzado XZ, Alzado YZ y Vista Isométrica 3D de Nivel 1 Config. A
     (simetría C3v: giro 120° en Z + espejo x→-x, SIN espejo y→-y; por eso el
     alzado YZ es asimétrico. Se verifica con `check_simetrias`.)
     con cotas reales en mm (a=100 mm, r_cav=50 mm, diedro 70.53°, holguras).
  2. `fig_t015_despiece_modos_nucleo.{svg,pdf,png}`:
     Despiece isométrico y sección XZ de los 3 modos de núcleo conmutables
     (O-0 hueco, O-1 bobina octaédrica horizontal, O-2 8 sub-tetraedros a/2).
  3. `fig_t015_configA_vs_configB.{svg,pdf,png}`:
     Contraste geométrico vectorial Config. A (Coaxial XY +Z/-Z) vs
     Config. B (Radial isotrópica en 8 diagonales octaédricas).

Salidas en `simulacion/salidas/diagramas_t015/` (y copia vectorial PDF/SVG en
`publication/figures/`).
"""

import math
import os
import shutil
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from core.geometry_core import (
    PyramidCoilSpec,
    _populate_pyramid_geometry,
    build_nivel1_stella8,
    rot_to_vertical,
    v_add,
    v_cross,
    v_dist,
    v_dot,
    v_scale,
    v_sub,
    v_unit,
)

OUT_DIR = os.path.join(ROOT, "simulacion", "salidas", "diagramas_t015")
PUB_FIG = os.path.join(ROOT, "publication", "figures")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PUB_FIG, exist_ok=True)

COL_UP = "#c85a17"      # cobre cálido (subred A, +Z, CCW)
COL_DN = "#1f6f9f"      # azul-plata frío (subred B, -Z, CW)
COL_OCT = "#2e8b57"     # verde esmeralda (octaedro / O-1)
COL_O2_UP = "#e07b39"   # naranja claro (O-2 UP)
COL_O2_DN = "#4fa3d1"   # azul claro (O-2 DOWN)
COL_FRAME = "#444444"


def build_config_b_radial_pyramids(asm_n1):
    """
    Construye Config. B (Radial isotrópica en las 8 diagonales octaédricas)
    usando EXACTAMENTE los mismos 8 tetraedros regulares del SSOT `asm_n1`:
      - Base del devanado = cara triangular compartida con el octaedro central.
      - Punta del devanado = vértice radial exterior (±d, ±d, ±d) rotado al marco Z.
      - Idénticos a_coil, height_coil, n_turns=18, wire_radius=0.95 mm y fillet.
    """
    edge_a = asm_n1.lattice_edge_a
    d = edge_a / math.sqrt(2.0)
    ref = asm_n1.pyramids[0]
    h_lift = (edge_a - ref.coil_base_edge) * 0.14

    rad_specs = []
    idx = 0
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1):
                raw_base = [
                    (sx * d, 0.0, 0.0),
                    (0.0, sy * d, 0.0),
                    (0.0, 0.0, sz * d),
                ]
                raw_apex = (sx * d, sy * d, sz * d)
                base3 = [rot_to_vertical(p) for p in raw_base]
                apex = rot_to_vertical(raw_apex)

                bc = v_scale(v_add(v_add(base3[0], base3[1]), base3[2]), 1.0 / 3.0)
                axis = v_unit(v_sub(apex, bc))  # apunta radialmente hacia afuera
                u_ax = v_unit(v_sub(base3[0], bc))
                # Ortogonalizar u_ax respecto a axis y fijar base dextrógira (u, v, axis)
                u_ax = v_unit(v_sub(u_ax, v_scale(axis, v_dot(u_ax, axis))))
                v_ax = v_cross(axis, u_ax)

                # Paridad tetraédrica exacta: subred A si sx*sy*sz == +1, B si -1
                parity = sx * sy * sz
                subred = "A" if parity > 0 else "B"
                sense = +1 if parity > 0 else -1
                idx += 1

                spec = PyramidCoilSpec(
                    coil_id=f"N1_RAD_{idx}_{subred}",
                    subred=subred,
                    winding_sense=sense,
                    star_id=0,
                    cube_ijk=(sx, sy, sz),
                    cell_base_verts=(base3[0], base3[1], base3[2]),
                    cell_apex_vert=apex,
                    base_center=bc,
                    axis_dir=axis,
                    u_axis=u_ax,
                    v_axis=v_ax,
                    lattice_edge_a=edge_a,
                    coil_base_edge=ref.coil_base_edge,
                    height_tet=ref.height_tet,
                    height_coil=ref.height_coil,
                    corner_fillet_base=ref.corner_fillet_base,
                    n_turns=ref.n_turns,
                    wire_radius=ref.wire_radius,
                    rib_radius=ref.rib_radius,
                )
                _populate_pyramid_geometry(spec, samples_per_turn=36, h_lift_from_base=h_lift)
                rad_specs.append(spec)
    return rad_specs


def iso_project(pts, azim_deg=35.0, elev_deg=24.0):
    """Proyección ortográfica isométrica 3D -> (u, v) en mm."""
    pts = np.asarray(pts, dtype=float) * 1e3
    az = math.radians(azim_deg)
    el = math.radians(elev_deg)
    # Ejes de cámara ortográfica
    u_vec = np.array([-math.sin(az), math.cos(az), 0.0])
    v_vec = np.array([-math.sin(el) * math.cos(az), -math.sin(el) * math.sin(az), math.cos(el)])
    depth = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    return pts @ u_vec, pts @ v_vec, pts @ depth


def draw_octahedron_edges(ax, oct_spec, proj_fn, color=COL_FRAME, lw=1.0, ls="--", alpha=0.65):
    verts = oct_spec.vertices
    a = oct_spec.lattice_edge_a
    for i in range(len(verts)):
        for j in range(i + 1, len(verts)):
            if abs(v_dist(verts[i], verts[j]) - a) < 1e-5:
                u, v = proj_fn(np.array([verts[i], verts[j]]))
                ax.plot(u, v, color=color, lw=lw, ls=ls, alpha=alpha, zorder=2)


def _save_all(fig, stem):
    for ext in ("svg", "pdf", "png"):
        dpi = 180 if ext == "png" else None
        p_out = os.path.join(OUT_DIR, f"{stem}.{ext}")
        fig.savefig(p_out, dpi=dpi, bbox_inches="tight")
        if ext in ("svg", "pdf"):
            shutil.copy2(p_out, os.path.join(PUB_FIG, f"{stem}.{ext}"))
    plt.close(fig)


def check_simetrias(asm, tol_mm=1.0):
    """Verifica numéricamente la simetría C3v del SSOT Nivel 1 Config. A.

    Devuelve (half_z_mm del octaedro, dict de simetrías). Tolerancia 1 mm
    porque el inicio de la hélice rompe la simetría puntual a ~0.2 mm.
    """
    cen = np.array([np.mean(p.winding_pts, axis=0) * 1e3 for p in asm.pyramids])

    def invariante(m):
        return all(min(np.linalg.norm(c - d) for d in cen) < tol_mm for c in m)

    t = 2 * math.pi / 3
    rz = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
    sim = {
        "C3_z": invariante(cen @ rz.T),
        "espejo_x": invariante(cen * np.array([-1, 1, 1])),
        "espejo_y": invariante(cen * np.array([1, -1, 1])),
    }
    assert sim["C3_z"] and sim["espejo_x"] and not sim["espejo_y"], f"Simetría C3v inesperada: {sim}"
    half_z = float(np.max(np.abs(np.asarray(asm.octahedra[0].vertices)[:, 2])) * 1e3)
    return half_z, sim


def fig1_vistas_ortogonales(asm):
    OCT_HALF_Z_MM, _sim = check_simetrias(asm)
    plt.rcParams.update({"font.size": 8.5, "axes.grid": True, "grid.alpha": 0.2})
    fig, axes = plt.subplots(2, 2, figsize=(12, 10.5))

    def p_xy(pts):
        arr = np.asarray(pts) * 1e3
        return arr[:, 0], arr[:, 1]

    def p_xz(pts):
        arr = np.asarray(pts) * 1e3
        return arr[:, 0], arr[:, 2]

    def p_yz(pts):
        arr = np.asarray(pts) * 1e3
        return arr[:, 1], arr[:, 2]

    def p_iso(pts):
        u, v, _ = iso_project(pts, azim_deg=36.0, elev_deg=23.0)
        return u, v

    views = [
        (axes[0, 0], "A) Planta XY (eje +Z hacia el lector)", "X [mm]", "Y [mm]", p_xy),
        (axes[0, 1], "B) Alzado XZ (espiras 100% horizontales en XY)", "X [mm]", "Z [mm]", p_xz),
        (axes[1, 0], "C) Alzado YZ (sin espejo y→−y: simetría C3v)", "Y [mm]", "Z [mm]", p_yz),
        (axes[1, 1], "D) Vista Isométrica 3D (Nivel 1 Config. A, O-0)", "u_iso [mm]", "v_iso [mm]", p_iso),
    ]

    for ax, title, xl, yl, pfn in views:
        draw_octahedron_edges(ax, asm.octahedra[0], pfn, color="#333333", lw=1.1, ls="--", alpha=0.65)
        for p in asm.pyramids:
            col = COL_UP if p.subred == "A" else COL_DN
            u, v = pfn(p.winding_pts)
            ax.plot(u, v, color=col, lw=0.75, alpha=0.88, zorder=3)
            # Costillas de armazón
            for r0, r1 in p.frame_ribs:
                ru, rv = pfn([r0, r1])
                ax.plot(ru, rv, color="#222222", lw=0.7, alpha=0.45, zorder=2)
        ax.set_aspect("equal")
        ax.set_xlabel(xl)
        ax.set_ylabel(yl)
        ax.set_title(title, fontweight="bold")
        ax.set_xlim(-125, 125)
        ax.set_ylim(-125, 125)

    # Cotas técnicas en Planta XY (axes[0,0])
    ax0 = axes[0, 0]
    circ = plt.Circle((0, 0), 35.0, fill=False, edgecolor="#2e8b57", ls=":", lw=1.2)
    ax0.add_patch(circ)
    ax0.annotate("Cavidad libre\nr < 35 mm (0.7 r_cav)", xy=(25, 25), xytext=(48, 82),
                 fontsize=7.5, color="#1e6b40",
                 arrowprops=dict(arrowstyle="->", color="#1e6b40", lw=0.9))
    ax0.annotate("", xy=(-50, -108), xytext=(50, -108),
                 arrowprops=dict(arrowstyle="<->", color="k", lw=1.0))
    ax0.text(0, -116, "a = 100.0 mm (arista celda IVM)", ha="center", va="top", fontsize=7.5)

    # Cotas técnicas en Alzado XZ (axes[0,1])
    ax1 = axes[0, 1]
    ax1.annotate("", xy=(95, -103), xytext=(95, 103),
                 arrowprops=dict(arrowstyle="<->", color="k", lw=1.0))
    ax1.text(99, 0, "H_tot = 206 mm\n(8 pirámides)", rotation=90, va="center", ha="left", fontsize=7.3)
    ax1.text(-118, 95, "4 UP (+Z, CCW)\n4 DOWN (-Z, CW)\nDiedro = 70.5288°\nHolgura mín = 1.76 mm",
             fontsize=7.3, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#aaaaaa", alpha=0.9))

    # Cotas en YZ (axes[1,0]); OCT_HALF_Z_MM se calcula del SSOT (ver check_simetrias)
    ax2 = axes[1, 0]
    ax2.text(122, -122, "Sin espejo y→−y: el conjunto tiene\nsimetría C3v (giro 120° en Z + espejo x→−x).\nEl sesgo del alzado YZ es correcto.",
             ha="right", va="bottom", fontsize=7.0, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#aaaaaa", alpha=0.9))
    ax2.annotate("", xy=(-95, -OCT_HALF_Z_MM), xytext=(-95, OCT_HALF_Z_MM),
                 arrowprops=dict(arrowstyle="<->", color="#2e8b57", lw=1.0))
    ax2.text(-99, 0, f"Octaedro central\nΔz = {2*OCT_HALF_Z_MM:.1f} mm", rotation=90, va="center", ha="right",
             fontsize=7.2, color="#1e6b40")

    # Leyenda unificada en Isométrica (axes[1,1])
    handles = [
        Line2D([0], [0], color=COL_UP, lw=2.0, label="Subred A: 4 pirámides UP (+Z, CCW)"),
        Line2D([0], [0], color=COL_DN, lw=2.0, label="Subred B: 4 pirámides DOWN (-Z, CW)"),
        Line2D([0], [0], color="#333333", lw=1.2, ls="--", label="Vacío octaédrico central (a=100 mm)"),
    ]
    axes[1, 1].legend(handles=handles, loc="lower left", fontsize=7.5, framealpha=0.92)

    fig.suptitle("T-015 — Vistas Ortogonales e Isométrica Acotadas (SSOT Nivel 1, Config. A Coaxial XY)",
                 fontsize=11.5, fontweight="bold", y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.98])
    _save_all(fig, "fig_t015_vistas_ortogonales")


def fig2_despiece_modos_nucleo(asm):
    plt.rcParams.update({"font.size": 8.5, "axes.grid": True, "grid.alpha": 0.2})
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 8.2))

    def p_iso(pts):
        u, v, _ = iso_project(pts, azim_deg=35.0, elev_deg=24.0)
        return u, v

    def p_xz(pts):
        arr = np.asarray(pts) * 1e3
        return arr[:, 0], arr[:, 2]

    modes = [
        ("Modo O-0: Núcleo Hueco\n(100% cavidad libre, holgura ext 1.76 mm)", "O0"),
        ("Modo O-1: Bobina Octaédrica Horizontal\n(1 bobina antiprismática, holgura 10.58 mm)", "O1"),
        ("Modo O-2: 8 Sub-Tetraedros Fractales (a/2)\n(4 UP + 4 DOWN en XY, holgura 1.39 mm)", "O2"),
    ]

    for col_i, (title, mtag) in enumerate(modes):
        for row_i, (pfn, rlabel, lim) in enumerate([(p_iso, "Isométrica 3D [mm]", 118), (p_xz, "Corte / Alzado XZ [mm]", 118)]):
            ax = axes[row_i, col_i]
            # Pirámides externas en tono atenuado para destacar el núcleo
            for p in asm.pyramids:
                c = COL_UP if p.subred == "A" else COL_DN
                u, v = pfn(p.winding_pts)
                ax.plot(u, v, color=c, lw=0.55, alpha=0.35 if mtag != "O0" else 0.80)
            draw_octahedron_edges(ax, asm.octahedra[0], pfn, color="#333333", lw=1.1, ls="--", alpha=0.7)

            if mtag == "O0":
                circ = plt.Circle((0, 0), 35.0, fill=True, fc="#2e8b57", alpha=0.12, ec="#2e8b57", ls=":", lw=1.3)
                ax.add_patch(circ)
                ax.text(0, 0, "Cavidad libre\nr < 35 mm", ha="center", va="center", fontsize=7.5,
                        color="#1e6b40", fontweight="bold",
                        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#2e8b57", alpha=0.90), zorder=6)
            elif mtag == "O1":
                u, v = pfn(asm.octahedra[0].coil_windings[0])
                ax.plot(u, v, color=COL_OCT, lw=1.3, alpha=0.95, zorder=5)
                ax.text(0, -108, "r_hilo=0.85 mm | L_hilo=3.05 m | r_int=29.8 mm", ha="center", fontsize=7.2, color="#1e6b40")
            elif mtag == "O2":
                for sp in asm.o2_inner_subtets:
                    sc = COL_O2_UP if sp.subred == "A" else COL_O2_DN
                    u, v = pfn(sp.winding_pts)
                    ax.plot(u, v, color=sc, lw=0.9, alpha=0.92, zorder=5)
                ax.text(0, -108, "8 bobinas a/2=50 mm | r_hilo=0.58 mm | k_max=0.0959", ha="center", fontsize=7.2, color="#8a3b00")

            ax.set_aspect("equal")
            ax.set_xlim(-lim, lim)
            ax.set_ylim(-lim, lim)
            if row_i == 0:
                ax.set_title(title, fontweight="bold", fontsize=9)
            if col_i == 0:
                ax.set_ylabel(rlabel)
            if row_i == 1:
                ax.set_xlabel("X [mm]")

    fig.suptitle("T-015 — Despiece Vectorial de los Tres Modos de Núcleo Octaédrico (O-0, O-1, O-2)",
                 fontsize=11.5, fontweight="bold", y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    _save_all(fig, "fig_t015_despiece_modos_nucleo")


def fig3_configA_vs_configB(asm, rad_specs):
    plt.rcParams.update({"font.size": 8.5, "axes.grid": True, "grid.alpha": 0.2})
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.6))

    def p_iso(pts):
        u, v, _ = iso_project(pts, azim_deg=35.0, elev_deg=23.0)
        return u, v

    for ax, specs, title, note in [
        (axes[0], asm.pyramids,
         "Config. A — Coaxial Vertical XY (+Z / -Z)\nTodas las espiras horizontales paralelas a XY",
         "4 UP (+Z, CCW) + 4 DOWN (-Z, CW)\nEjes dipolares paralelos al eje Z"),
        (axes[1], rad_specs,
         "Config. B — Radial Isotrópica (8 Diagonales)\nEspirales paralelas a las 8 caras octaédricas",
         "8 ejes radiales (±1, ±1, ±1)/√3\nMismos 8 tetraedros SSOT y masa de cobre"),
    ]:
        draw_octahedron_edges(ax, asm.octahedra[0], p_iso, color="#333333", lw=1.0, ls="--", alpha=0.6)
        for p in specs:
            col = COL_UP if p.subred == "A" else COL_DN
            u, v = p_iso(p.winding_pts)
            ax.plot(u, v, color=col, lw=0.8, alpha=0.88)
            # Flecha de eje dipolar real: en Config. A axis_dir ya es +Z (UP) / -Z (DOWN);
            # en Config. B axis_dir apunta radialmente hacia afuera en las 8 diagonales
            cen = np.mean(p.winding_pts, axis=0)
            tip = cen + np.asarray(p.axis_dir) * 0.034
            u0, v0 = p_iso([cen])
            u1, v1 = p_iso([tip])
            arr_col = "#7a2c00" if p.subred == "A" else "#0c3c59"
            ax.annotate("", xy=(u1[0], v1[0]), xytext=(u0[0], v0[0]),
                        arrowprops=dict(arrowstyle="-|>", color=arr_col, lw=1.4, mutation_scale=11), zorder=6)
        ax.set_aspect("equal")
        ax.set_xlim(-125, 125)
        ax.set_ylim(-125, 125)
        ax.set_xlabel("u_iso [mm]")
        ax.set_ylabel("v_iso [mm]")
        ax.set_title(title, fontweight="bold")
        ax.text(-118, -116, note, fontsize=7.6,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#aaaaaa", alpha=0.92))

    fig.suptitle("T-015 — Comparación Arquitectónica Vectorial: Config. A (Coaxial XY) vs Config. B (Radial)",
                 fontsize=11.5, fontweight="bold", y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    _save_all(fig, "fig_t015_configA_vs_configB")


def main():
    asm = build_nivel1_stella8()
    rad_specs = build_config_b_radial_pyramids(asm)
    fig1_vistas_ortogonales(asm)
    fig2_despiece_modos_nucleo(asm)
    fig3_configA_vs_configB(asm, rad_specs)
    print(f"[OK] Diagramas vectoriales T-015 generados en: {OUT_DIR} y {PUB_FIG}")


if __name__ == "__main__":
    main()
