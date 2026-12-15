# -*- coding: utf-8 -*-
"""
simulacion/sensibilidad_fase_mc.py — Monte Carlo unificado N=1000 (con IC 95% bootstrap),
comparación en denominador común (B_5R,p95 [nT] y dB frente a AH-6), auditoría de holgura
bajo perturbación mecánica y barrido de presupuesto de fase inter-canal a 100 kHz
(Delta_phi_max in {0.1, 0.5, 1.0, 2.0, 5.0} deg).

No modifica `em_core.py`; reutiliza el motor EM verificado en T-030 y paraleliza
con ProcessPoolExecutor compartiendo el tensor B_unit entre Config_B Hedgehog y Alterno.
"""

import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SIM_DIR = ROOT / "simulacion"
for p in (str(ROOT), str(SIM_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.geometry_core import build_nivel1_stella8
from em_core import (
    build_nivel1_coils,
    mp_B,
    mp_sources_from_polylines,
    neumann_L,
    neumann_M,
    r_ac,
    z_matrix,
)
from piloto_nivel1 import F_NOM, R_CHAR, fibonacci_sphere, normalize_currents
from auditoria_piloto import rotate_translate_coil
from comparativa_configA_vs_B import build_config_b_coils

SALIDAS = SIM_DIR / "salidas"
W0 = 2.0 * math.pi * F_NOM
N_TRIALS = 1000
SEED = 20261215


def bootstrap_quantile_ci(vals: np.ndarray, q: float, n_boot: int = 1000, seed: int = 99) -> dict:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    qs = np.percentile(vals[idx], q, axis=1)
    return {
        "est": float(np.percentile(vals, q)),
        "ci95_lo": float(np.percentile(qs, 2.5)),
        "ci95_hi": float(np.percentile(qs, 97.5)),
    }


from scipy.spatial import cKDTree

def _eval_clearance_fast(coils_pts: list[np.ndarray], rw: float) -> float:
    # Exact surface-to-surface clearance across all winding vertices (excluding closing return pts[-3:])
    pts_w = [p[:-3] for p in coils_pts]
    trees = [cKDTree(p) for p in pts_w]
    dmin = 1e9
    for i in range(len(pts_w)):
        for j in range(i + 1, len(pts_w)):
            d, _ = trees[j].query(pts_w[i], k=1)
            gap = float(np.min(d)) - 2.0 * rw
            if gap < dmin:
                dmin = gap
    return dmin * 1e3


def _worker_batch(args):
    coils, pts_5R, drs, angs = args
    n_b = len(drs)
    n_c = len(coils)
    rw = coils[0].wire_radius
    B_unit = np.empty((n_b, n_c, len(pts_5R), 3), dtype=np.float64)
    clrs = np.empty(n_b, dtype=np.float64)
    for t in range(n_b):
        pert_paths = [
            rotate_translate_coil(coils[i], drs[t, i], angs[t, i])
            for i in range(n_c)
        ]
        for i, p in enumerate(pert_paths):
            src = mp_sources_from_polylines([p], [1.0])
            B_unit[t, i] = mp_B(src, pts_5R) * 1e9
        clrs[t] = _eval_clearance_fast(pert_paths, rw)
    return B_unit, clrs


def compute_b_unit_parallel(coils: list, pts_5R: np.ndarray, rng: np.random.Generator, n_trials: int):
    n_c = len(coils)
    drs = rng.uniform(-0.2e-3, 0.2e-3, size=(n_trials, n_c, 3))
    angs = rng.uniform(-0.5, 0.5, size=(n_trials, n_c, 3))
    n_workers = min(os.cpu_count() or 4, 8)
    chunks = np.array_split(np.arange(n_trials), n_workers)
    tasks = [(coils, pts_5R, drs[idx], angs[idx]) for idx in chunks if len(idx) > 0]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        parts = list(ex.map(_worker_batch, tasks))
    B_unit = np.concatenate([p[0] for p in parts], axis=0)
    clrs = np.concatenate([p[1] for p in parts], axis=0)
    return B_unit, clrs


def eval_mode(name: str, coils: list, cur_dark: np.ndarray, ref_dip_nT: float,
              ah6_5R_nT: float, P_target: float, B_unit: np.ndarray, clrs: np.ndarray,
              R_vec: np.ndarray, L_nom: np.ndarray, M_nom: np.ndarray,
              rng: np.random.Generator) -> dict:
    n_trials, n_c = B_unit.shape[:2]
    C_nom = 1.0 / (W0 * W0 * L_nom)
    Z_nom = z_matrix(L_nom, M_nom, R_vec, C_nom, W0)
    V_nom = Z_nom @ cur_dark

    dI = 1.0 + 0.02 * rng.uniform(-1.0, 1.0, size=(n_trials, n_c))
    dL = 1.0 + 0.02 * rng.uniform(-1.0, 1.0, size=(n_trials, n_c))
    dC = 1.0 + 0.02 * rng.uniform(-1.0, 1.0, size=(n_trials, n_c))

    def eval_currents(I_complex: np.ndarray) -> dict:
        B_re = np.einsum("tc,tcpk->tpk", I_complex.real, B_unit)
        B_im = np.einsum("tc,tcpk->tpk", I_complex.imag, B_unit)
        B_mag = np.sqrt(np.sum(B_re * B_re + B_im * B_im, axis=-1))
        B_mean = np.mean(B_mag, axis=-1)
        att_own = 20.0 * np.log10(ref_dip_nT / np.maximum(B_mean, 1e-12))
        att_ah6 = 20.0 * np.log10(ah6_5R_nT / np.maximum(B_mean, 1e-12))
        return {
            "B_5R_p95_nT": bootstrap_quantile_ci(B_mean, 95.0, seed=101),
            "B_5R_med_nT": float(np.median(B_mean)),
            "att_own_p05_dB": bootstrap_quantile_ci(att_own, 5.0, seed=102),
            "att_own_med_dB": float(np.median(att_own)),
            "att_ah6_p05_dB": bootstrap_quantile_ci(att_ah6, 5.0, seed=103),
            "att_ah6_med_dB": float(np.median(att_ah6)),
        }

    I_legacy = cur_dark[None, :] * dI * np.exp(1j * 0.05 * (dL * dC - 1.0))
    res_legacy = eval_currents(I_legacy)

    I_openv = np.empty((n_trials, n_c), dtype=np.complex128)
    for t in range(n_trials):
        Z_p = z_matrix(L_nom * dL[t], M_nom, R_vec, C_nom * dC[t], W0)
        Iv = np.linalg.solve(Z_p, V_nom * dI[t])
        Pv = float(np.sum(R_vec * np.abs(Iv) ** 2))
        if Pv > 0.0:
            Iv *= math.sqrt(P_target / Pv)
        I_openv[t] = Iv
    res_openv = eval_currents(I_openv)

    phase_sweep = {}
    for deg in (0.1, 0.5, 1.0, 2.0, 5.0):
        rad = math.radians(deg)
        dphi = rng.uniform(-rad, rad, size=(n_trials, n_c))
        I_ph = cur_dark[None, :] * dI * np.exp(1j * dphi)
        phase_sweep[f"deg_{deg:.1f}"] = eval_currents(I_ph)

    return {
        "name": name,
        "n_trials": n_trials,
        "ref_own_dipolar_5R_nT": ref_dip_nT,
        "clearance_mc_min_mm": float(np.min(clrs)),
        "clearance_mc_p05_mm": float(np.percentile(clrs, 5.0)),
        "clearance_mc_collisions": int(np.sum(clrs <= 0.0)),
        "ctrlI_legacy_011deg": res_legacy,
        "openV_lazo_abierto": res_openv,
        "phase_jitter_sweep": phase_sweep,
    }


def main():
    cmp_ab = json.loads((SALIDAS / "comparativa_configA_vs_B.json").read_text(encoding="utf-8"))
    ah6_5R_nT = cmp_ab["H2"]["B_far_nT"]["5R"]["AH6_activo_m0"]
    ref_A_nT = cmp_ab["H2"]["B_far_nT"]["5R"]["Config_A_EnFase"]
    ref_B_nT = cmp_ab["H2"]["B_far_nT"]["5R"]["Config_B_DipolarZ"]
    P_target = cmp_ab["P_target_W"]

    asm_n1 = build_nivel1_stella8()
    coils_A, _, _ = build_nivel1_coils()
    coils_B, _ = build_config_b_coils(asm_n1)

    cur_A_dark = normalize_currents(coils_A, np.ones(8), F_NOM, P_target)[0]
    cur_B_hedge = normalize_currents(coils_B, np.array([float(c.sense) for c in coils_B]), F_NOM, P_target)[0]
    cur_B_alt = normalize_currents(coils_B, np.ones(8), F_NOM, P_target)[0]

    pts_5R = fibonacci_sphere(60, 5.0 * R_CHAR)
    rng = np.random.default_rng(SEED)

    print(f"[MC] Calculando B_unit paralelo N={N_TRIALS} para Config A y Config B...", flush=True)
    R_A, _, _ = r_ac(coils_A, F_NOM)
    L_A = neumann_L(coils_A, n_sub=6)
    M_A = neumann_M(coils_A, n_sub=4)
    B_A, clrs_A = compute_b_unit_parallel(coils_A, pts_5R, rng, N_TRIALS)
    print(f"[MC] Config A B_unit listo (clear_min={np.min(clrs_A):.2f} mm, col={int(np.sum(clrs_A<=0))})", flush=True)

    R_B, _, _ = r_ac(coils_B, F_NOM)
    L_B = neumann_L(coils_B, n_sub=6)
    M_B = neumann_M(coils_B, n_sub=4)
    B_B, clrs_B = compute_b_unit_parallel(coils_B, pts_5R, rng, N_TRIALS)
    print(f"[MC] Config B B_unit listo (clear_min={np.min(clrs_B):.2f} mm, col={int(np.sum(clrs_B<=0))})", flush=True)

    res_A = eval_mode("Config_A_Oscuro", coils_A, cur_A_dark, ref_A_nT, ah6_5R_nT, P_target, B_A, clrs_A, R_A, L_A, M_A, rng)
    res_BH = eval_mode("Config_B_Hedgehog", coils_B, cur_B_hedge, ref_B_nT, ah6_5R_nT, P_target, B_B, clrs_B, R_B, L_B, M_B, rng)
    res_BA = eval_mode("Config_B_Alterno", coils_B, cur_B_alt, ref_B_nT, ah6_5R_nT, P_target, B_B, clrs_B, R_B, L_B, M_B, rng)

    out = {
        "n_trials": N_TRIALS,
        "seed": SEED,
        "f_Hz": F_NOM,
        "ah6_5R_nT": ah6_5R_nT,
        "Config_A_Oscuro": res_A,
        "Config_B_Hedgehog": res_BH,
        "Config_B_Alterno": res_BA,
    }
    out_path = SALIDAS / "sensibilidad_fase_mc.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Guardado {out_path}", flush=True)

    for k in ("Config_A_Oscuro", "Config_B_Hedgehog", "Config_B_Alterno"):
        r = out[k]
        leg = r["ctrlI_legacy_011deg"]
        ov = r["openV_lazo_abierto"]
        print(
            f"  {k:18s} | clear_min={r['clearance_mc_min_mm']:.2f}mm (col={r['clearance_mc_collisions']}) "
            f"| Ctrl-I B95={leg['B_5R_p95_nT']['est']:.3f}nT (vs AH6: {leg['att_ah6_p05_dB']['est']:.2f} [{leg['att_ah6_p05_dB']['ci95_lo']:.2f},{leg['att_ah6_p05_dB']['ci95_hi']:.2f}] dB; vs own: {leg['att_own_p05_dB']['est']:.2f} [{leg['att_own_p05_dB']['ci95_lo']:.2f},{leg['att_own_p05_dB']['ci95_hi']:.2f}] dB) "
            f"| Open-V B95={ov['B_5R_p95_nT']['est']:.2f}nT (vs own: {ov['att_own_p05_dB']['est']:.2f} [{ov['att_own_p05_dB']['ci95_lo']:.2f},{ov['att_own_p05_dB']['ci95_hi']:.2f}] dB)"
        )
        sw = r["phase_jitter_sweep"]
        sw_str = " | ".join(
            f"{d}: B95={sw[d]['B_5R_p95_nT']['est']:.2f}nT (own {sw[d]['att_own_p05_dB']['est']:.1f}dB / AH6 {sw[d]['att_ah6_p05_dB']['est']:.1f}dB)"
            for d in ("deg_0.1", "deg_0.5", "deg_1.0", "deg_2.0", "deg_5.0")
        )
        print(f"    Phase sweep: {sw_str}")


if __name__ == "__main__":
    main()
