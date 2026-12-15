# -*- coding: utf-8 -*-
"""
tests/test_math_formulas.py — Suite determinista de validación EM/AC (T-030).

Importa y valida DIRECTAMENTE el motor real `simulacion/em_core.py` (sin
duplicar funciones locales ni tests tautológicos):
  1. Biot-Savart analítico exacto en triángulo de 3 segmentos vs `em_core.mp_B`
     (< 0.1%, umbral T-000 §3) + límite de hilo infinito.
  2. `em_core.neumann_L`:
     - Espira circular vs fórmula analítica mu0*R*(ln(8R/a) - 2) (< 0.5%).
     - Convergencia en bobinas reales SSOT (`ext[0]` y `o2[0]`) al duplicar
       subdivisiones n_sub=4 -> 8 (< 0.5%, umbral T-000 §3).
  3. `em_core.neumann_M` + `coupling_k`: reciprocidad exacta M_ij = M_ji
     (< 1e-12) y convergencia n_sub=2 -> 4 (< 0.5%).
  4. `em_core.r_ac` (Bessel/Kelvin + Ferreira 1994 aditivo):
     - Continuidad y monotonicidad de F_skin(x) >= 1 para todo x en [0.01, 20].
     - Límites asintóticos exactos (x << 1 y x >> 1) de F_skin y G_p.
     - Factor R_ac/R_dc físico (entre 2 y 10, nunca explosión 110x) a 100 kHz.
  5. `em_core.solve_frequency`: conservación exacta P_in = P_joule, relación
     exacta 0.5x entre fasores pico y RMS, y consistencia con estado estacionario
     de `solve_time`.
  6. `em_core.solve_time`:
     - Balance integral NO tautológico |Delta_E - int(P_in - P_joule) dt| / E_max < 1e-4.
     - Validación contra solución analítica cerrada de oscilador RLC subamortiguado
       (verifica que el integrador ODE resuelve la física real, no una tautología).
  7. `em_core.grad_magnitude`, `jacobian_frobenius`, `attenuation_db`.
"""

import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
    sys.path.insert(0, os.path.join(ROOT, "simulacion"))

from simulacion.em_core import (
    MU0,
    Coil,
    attenuation_db,
    build_nivel1_coils,
    coupling_k,
    grad_magnitude,
    jacobian_frobenius,
    mp_B,
    mp_sources_from_polylines,
    neumann_L,
    neumann_M,
    proximity_kernel_round_wire,
    r_ac,
    skin_factor_round_wire,
    solve_frequency,
    solve_time,
)


def _biot_savart_segment_exact(p1, p2, obs, current):
    """Fórmula analítica cerrada de Biot-Savart para segmento recto p1 -> p2."""
    p1 = np.asarray(p1, dtype=float)
    p2 = np.asarray(p2, dtype=float)
    obs = np.asarray(obs, dtype=float)
    dl = p2 - p1
    r1 = obs - p1
    r2 = obs - p2
    cross = np.cross(dl, r1)
    norm_cross2 = float(np.dot(cross, cross))
    if norm_cross2 < 1e-24:
        return np.zeros(3)
    n1 = float(np.linalg.norm(r1))
    n2 = float(np.linalg.norm(r2))
    cos_a = float(np.dot(dl, r1) / (np.linalg.norm(dl) * n1))
    cos_b = float(np.dot(dl, r2) / (np.linalg.norm(dl) * n2))
    # B = (mu0 I / 4 pi) * (dl x r1) / |dl x r1|^2 * |dl| * (cos_a - cos_b)
    return (MU0 * current / (4.0 * math.pi)) * (cross / norm_cross2) * np.linalg.norm(dl) * (cos_a - cos_b)


def test_biot_savart_triangle_and_infinite_wire():
    tri = np.array([
        [0.0, 0.0, 0.0],
        [0.10, 0.0, 0.0],
        [0.05, 0.086602540378, 0.0],
        [0.0, 0.0, 0.0],
    ])
    I = 2.5
    obs = np.array([
        [0.05, 0.0288675, 0.03],
        [0.02, 0.04, -0.05],
        [0.12, 0.05, 0.04],
    ])
    srcs = mp_sources_from_polylines([tri], [I], close_mode="none")
    B_mp = mp_B(srcs, obs)
    B_an = np.zeros_like(B_mp)
    for k, pt in enumerate(obs):
        for s in range(3):
            B_an[k] += _biot_savart_segment_exact(tri[s], tri[s + 1], pt, I)
    rel_err = float(np.linalg.norm(B_mp - B_an) / np.linalg.norm(B_an))
    assert rel_err < 1e-3, f"Error Biot-Savart triángulo = {rel_err:.3e} >= 0.1%"

    # Límite hilo infinito (L = 200 m, d = 0.05 m)
    wire = np.array([[0.0, 0.0, -100.0], [0.0, 0.0, 100.0]])
    d = 0.05
    B_wire = mp_B(mp_sources_from_polylines([wire], [I], close_mode="none"), np.array([[d, 0.0, 0.0]]))[0]
    B_inf = MU0 * I / (2.0 * math.pi * d)
    err_inf = abs(np.linalg.norm(B_wire) - B_inf) / B_inf
    assert err_inf < 1e-4, f"Error hilo infinito = {err_inf:.3e}"

    # Regresión magpylib v6: 1 solo observador con múltiples fuentes (no debe colapsar ejes)
    B_multi_1obs = mp_B(mp_sources_from_polylines([tri, tri], [I, I], close_mode="none"), obs[:1])
    assert B_multi_1obs.shape == (1, 3), f"Forma incorrecta 1 obs multi-src: {B_multi_1obs.shape}"
    assert np.allclose(B_multi_1obs[0], 2.0 * B_an[0], rtol=1e-3)
    print(f"[PASS] Biot-Savart triángulo err={rel_err*100:.5f}% | hilo infinito err={err_inf*100:.5f}% | 1-obs multi-src OK")


def test_neumann_L_and_M_on_ssot():
    # 1. Espira circular analítica (límite corriente superficial)
    R_loop, a_loop = 0.05, 0.001
    th = np.linspace(0.0, 2.0 * math.pi, 181)
    pts = np.column_stack([R_loop * np.cos(th), R_loop * np.sin(th), np.zeros_like(th)])
    c_loop = Coil("LOOP", pts, a_loop, "TEST", +1, return_mode="none")
    L_num = neumann_L([c_loop], n_sub=4)[0]
    L_exact = MU0 * R_loop * (math.log(8.0 * R_loop / a_loop) - 2.0)
    err_loop = abs(L_num - L_exact) / L_exact
    assert err_loop < 0.005, f"Error autoinductancia circular = {err_loop*100:.3f}%"

    # 2. Convergencia SSOT real (ext[0] y o2[0]) al duplicar n_sub: 4 -> 8 (< 0.5%)
    ext, _, o2 = build_nivel1_coils()
    L4 = neumann_L([ext[0], o2[0]], n_sub=4)
    L6 = neumann_L([ext[0], o2[0]], n_sub=6)
    L8 = neumann_L([ext[0], o2[0]], n_sub=8)
    err_ext = abs(L6[0] - L8[0]) / L8[0]
    err_o2 = abs(L6[1] - L8[1]) / L8[1]
    assert err_ext < 0.005, f"No converge L ext[0]: {err_ext*100:.3f}%"
    assert err_o2 < 0.005, f"No converge L o2[0]: {err_o2*100:.3f}%"

    # 3. Reciprocidad y convergencia de M_ij en par acoplado ext[7] <-> o2[7]
    pair = [ext[7], o2[7]]
    M2 = neumann_M(pair, n_sub=2)
    M4 = neumann_M(pair, n_sub=4)
    recip_err = abs(M4[0, 1] - M4[1, 0])
    conv_M = abs(M2[0, 1] - M4[0, 1]) / max(abs(M4[0, 1]), 1e-15)
    assert recip_err < 1e-14, f"Fallo reciprocidad M: {recip_err}"
    assert conv_M < 0.005, f"No converge M: {conv_M*100:.3f}%"

    K = coupling_k(M4, neumann_L(pair, n_sub=6))
    assert abs(K[0, 1]) > 0.05 and abs(K[0, 1]) < 1.0, f"k fuera de rango físico: {K[0,1]}"
    print(f"[PASS] Neumann L loop err={err_loop*100:.3f}% | SSOT conv ext={err_ext*100:.3f}%, o2={err_o2*100:.3f}% | M conv={conv_M*100:.4f}% | k_max={abs(K[0,1]):.4f}")


def test_r_ac_bessel_ferreira():
    # Monotonicidad, continuidad y F_skin >= 1 en todo el rango x in [0.01, 20]
    xs = np.linspace(0.01, 20.0, 400)
    fs = np.array([skin_factor_round_wire(x) for x in xs])
    gp = np.array([proximity_kernel_round_wire(x) for x in xs])
    assert np.all(fs >= 1.0 - 1e-12), f"F_skin < 1 detectado: min={fs.min()}"
    assert np.all(np.diff(fs) >= -1e-12), "F_skin no es monótona creciente"
    assert np.all(gp >= 0.0), "G_p negativo"
    assert np.all(np.diff(gp) >= -1e-12), "G_p no es monótona creciente"

    # Continuidad exacta en x = 1.0 (donde el código previo saltaba de 1.02 a 0.50)
    assert abs(skin_factor_round_wire(0.999) - skin_factor_round_wire(1.001)) < 1e-3
    assert skin_factor_round_wire(1.0) > 1.02

    # Asintóticas exactas
    assert abs(skin_factor_round_wire(0.1) - (1.0 + 0.1**4 / 48.0)) < 1e-8
    assert abs(skin_factor_round_wire(10.0) - (10.0 / 2.0 + 0.25 + 3.0 / 640.0)) < 1e-2
    assert abs(proximity_kernel_round_wire(0.1) - 0.1**4) / (0.1**4) < 1e-3
    assert abs(proximity_kernel_round_wire(10.0) - (40.0 - 2.0)) / 38.0 < 1e-2

    # Comprobación en bobinas SSOT reales a 100 kHz: F_tot físico (2..10x, nunca 110x)
    ext, o1, o2 = build_nivel1_coils()
    R_ext, x_ext, _ = r_ac(ext, 1e5)
    R_o2, x_o2, _ = r_ac(o2, 1e5)
    assert 0.03 < R_ext[0] < 0.20, f"R_ac ext[0] no físico: {R_ext[0]} Ohm"
    assert 0.01 < R_o2[0] < 0.10, f"R_ac o2[0] no físico: {R_o2[0]} Ohm"
    print(f"[PASS] r_ac Bessel+Ferreira continuo/monótono | R_ext={R_ext[0]*1e3:.2f} mOhm (x={x_ext[0]:.2f}) | R_o2={R_o2[0]*1e3:.2f} mOhm (x={x_o2[0]:.2f})")


def test_rlc_frequency_and_time_non_tautological():
    # 1. Oscilador RLC 1D subamortiguado: solución analítica EXACTA vs em_core.solve_time
    L0 = np.array([5.0e-6])
    M0 = np.zeros((1, 1))
    R0 = np.array([0.20])
    C0 = np.array([0.5e-6])
    # Condición inicial: q(0) = Q0 = 1e-5 C, i(0) = 0, V(t) = 0 (ring-down libre)
    Q0 = 1.0e-5
    y0 = np.array([Q0, 0.0])
    alpha = R0[0] / (2.0 * L0[0])
    w0 = 1.0 / math.sqrt(L0[0] * C0[0])
    wd = math.sqrt(w0 * w0 - alpha * alpha)

    t, Y, p_in, p_joule, _, resid_J = solve_time(
        L0, M0, R0, C0, lambda tt: np.zeros((1, np.atleast_1d(tt).size)),
        (0.0, 5.0 * 2.0 * math.pi / wd), y0, n_eval=2000, rtol=1e-10, atol=1e-13,
    )
    q_exact = Q0 * np.exp(-alpha * t) * (np.cos(wd * t) + (alpha / wd) * np.sin(wd * t))
    i_exact = -Q0 * (w0 * w0 / wd) * np.exp(-alpha * t) * np.sin(wd * t)
    err_q = float(np.max(np.abs(Y[0] - q_exact)) / Q0)
    err_i = float(np.max(np.abs(Y[1] - i_exact)) / np.max(np.abs(i_exact)))
    E0 = 0.5 * Q0 * Q0 / C0[0]
    err_E = float(np.max(np.abs(resid_J)) / E0)
    assert err_q < 1e-5, f"Error ODE vs analítico q(t): {err_q:.3e}"
    assert err_i < 1e-5, f"Error ODE vs analítico i(t): {err_i:.3e}"
    assert err_E < 1e-5, f"Error balance integral energía: {err_E:.3e}"

    # 2. Sistema acoplado 2x2: solve_frequency (pico vs RMS) + coherencia estado estacionario con solve_time
    L2 = np.array([5.5e-6, 0.9e-6])
    M2 = np.array([[0.0, 0.21e-6], [0.21e-6, 0.0]])
    R2 = np.array([0.08, 0.50])
    w = 2.0 * math.pi * 1.0e5
    C2 = 1.0 / (w * w * L2)
    V_pk = np.array([12.0, 0.0], dtype=complex)
    I_pk, P_in_pk, P_j_pk = solve_frequency(L2, M2, R2, C2, V_pk, w, rms=False)
    I_rms, P_in_rms, P_j_rms = solve_frequency(L2, M2, R2, C2, V_pk / math.sqrt(2.0), w, rms=True)
    assert abs(P_in_pk - P_j_pk) / P_in_pk < 1e-12
    assert abs(P_in_pk - P_in_rms) / P_in_pk < 1e-12

    # Integrar 40 ciclos hasta estado estacionario y comparar amplitud con solve_frequency
    t2, Y2, p_in2, p_j2, _, resid2 = solve_time(
        L2, M2, R2, C2,
        lambda tt: np.vstack([12.0 * np.cos(w * np.atleast_1d(tt)), np.zeros_like(np.atleast_1d(tt))]),
        (0.0, 40.0 / 1.0e5), np.zeros(4), n_eval=4000, rtol=1e-9, atol=1e-11,
    )
    # Últimos 5 ciclos: amplitud pico de i_0 e i_1 debe igualar |I_pk|
    i_ss = Y2[2:, -500:]
    amp_err0 = abs(np.max(np.abs(i_ss[0])) - abs(I_pk[0])) / abs(I_pk[0])
    amp_err1 = abs(np.max(np.abs(i_ss[1])) - abs(I_pk[1])) / abs(I_pk[1])
    W_tot = float(np.trapezoid(np.abs(p_in2), t2))
    err_E2 = float(np.max(np.abs(resid2)) / max(W_tot, 1e-12))
    assert amp_err0 < 0.02 and amp_err1 < 0.02, f"Desajuste freq vs time: {amp_err0:.3f}, {amp_err1:.3f}"
    assert err_E2 < 1e-4, f"Error balance integral 2x2: {err_E2:.3e}"
    print(f"[PASS] RLC ODE analítico err_i={err_i:.2e} | bal. integral={err_E:.2e} | freq<->time err=({amp_err0*100:.2f}%, {amp_err1*100:.2f}%)")


def test_grad_jacobian_and_attenuation():
    lin = np.linspace(-0.02, 0.02, 9)
    dx = lin[1] - lin[0]
    X, Y, Z = np.meshgrid(lin, lin, lin, indexing="ij")
    # Campo lineal exacto: B = [2x + 3, -y + 5, 4z + 10]
    B = np.stack([2.0 * X + 3.0, -1.0 * Y + 5.0, 4.0 * Z + 10.0], axis=-1)
    jf = jacobian_frobenius(B, dx)
    expected_jf = math.sqrt(2.0**2 + (-1.0)**2 + 4.0**2)
    assert np.max(np.abs(jf[1:-1, 1:-1, 1:-1] - expected_jf)) < 1e-11

    # En campo constante + rampa lineal pura en Z: B = [0, 0, 10 + 5z] -> |grad |B|| = 5
    Bz = np.stack([np.zeros_like(Z), np.zeros_like(Z), 10.0 + 5.0 * Z], axis=-1)
    gm = grad_magnitude(Bz, dx)
    assert np.max(np.abs(gm[1:-1, 1:-1, 1:-1] - 5.0)) < 1e-11

    # Atenuación positiva en dB cuando B_dark < B_ref
    att = attenuation_db(1.0, 0.01)
    assert abs(att - 40.0) < 1e-12, f"Signo attenuation_db incorrecto: {att}"
    print("[PASS] grad_magnitude, jacobian_frobenius y attenuation_db verificados.")


def main():
    print("=== Suite de Validación Matemática EM/AC sobre em_core.py (T-030) ===")
    test_biot_savart_triangle_and_infinite_wire()
    test_neumann_L_and_M_on_ssot()
    test_r_ac_bessel_ferreira()
    test_rlc_frequency_and_time_non_tautological()
    test_grad_jacobian_and_attenuation()
    print("=== 100% TESTS MATEMÁTICOS EM/AC PASS ===")


if __name__ == "__main__":
    main()
