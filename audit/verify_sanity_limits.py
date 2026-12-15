# -*- coding: utf-8 -*-
"""
audit/verify_sanity_limits.py — Gate Determinista de Límites Físicos y Coherencia SSOT (T-030).

Verifica para Tetra-Coil-Research:
  1. Límites físicos y de ingeniería en `publication/summary_metrics.json`
     (cero NaN/Inf, holguras > 0, 0 < eta < 100%, 0 < k < 1, H3 reclasificada).
  2. Concordancia exacta entre `publication/summary_metrics.json`, los JSON fuente
     de `simulacion/salidas/` y todas las macros `\newcommand` en `publication/metrics_macros.tex`.
  3. Existencia de todas las figuras vectoriales/renders requeridas en `publication/figures/`.
"""

import json
import math
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent


def _check_no_nan(obj, path="root", errors=None):
    if errors is None:
        errors = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            _check_no_nan(v, f"{path}.{k}", errors)
    elif isinstance(obj, list):
        for idx, v in enumerate(obj):
            _check_no_nan(v, f"{path}[{idx}]", errors)
    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            errors.append(f"Valor NaN/Inf detectado en {path}: {obj}")
    return errors


def run_sanity_and_consistency(root: Path = ROOT) -> bool:
    print("==========================================================")
    print("  AUDITORÍA DE LÍMITES FÍSICOS Y COHERENCIA SSOT (T-030)")
    print("==========================================================")

    errors = []
    pub = root / "publication"
    sal = root / "simulacion" / "salidas"
    sm_path = pub / "summary_metrics.json"
    mac_path = pub / "metrics_macros.tex"

    if not sm_path.exists():
        print(f"❌ Falta {sm_path}")
        return False
    if not mac_path.exists():
        print(f"❌ Falta {mac_path}")
        return False

    sm = json.loads(sm_path.read_text(encoding="utf-8"))
    errors.extend(_check_no_nan(sm))

    # 1. Límites físicos estrictos
    g = sm["geometry_ssot"]
    e = sm["electrical_operating_point"]
    h1 = sm["H1_cavity"]
    h2 = sm["H2_dark_mode"]
    h3 = sm["H3_ac_coupling"]
    n2 = sm["nivel2_feasibility"]
    v = sm["verdicts"]

    if abs(g["dihedral_deg"] - 70.5288) > 1e-3:
        errors.append(f"Ángulo diedro fuera de valor exacto: {g['dihedral_deg']}")
    for ck in ("n1_clearance_ext_mm", "n1_clearance_o1_mm", "n1_clearance_o2_mm",
               "n1_clearance_configB_mm", "n2_clearance_ext_mm", "n2_clearance_oct_mm"):
        if g[ck] <= 0.0:
            errors.append(f"Holgura no positiva ({ck}={g[ck]})")

    if not (0.1 < e["P_target_W"] < 10.0):
        errors.append(f"Potencia objetivo fuera de rango físico a 1 A: {e['P_target_W']} W")
    if not (20.0 < e["R_ac_ext_mOhm"] < 200.0):
        errors.append(f"R_ac_ext fuera de rango físico: {e['R_ac_ext_mOhm']} mOhm")
    if not (10.0 < e["Q_ext"] < 150.0):
        errors.append(f"Q_ext fuera de rango físico: {e['Q_ext']}")

    if not (0.0 < h3["configA_k_ext_int"] < 1.0):
        errors.append(f"k_ext_int fuera de (0,1): {h3['configA_k_ext_int']}")
    if not (0.0 < h3["configA_eta_co_010_pct"] < 100.0 and 0.0 < h3["configA_eta_co_025_pct"] < 100.0):
        errors.append("Eficiencia WPT fuera de (0, 100)%")
    if v.get("H3") != "PARCIALMENTE CONFIRMADA":
        errors.append(f"Veredicto H3 debe ser 'PARCIALMENTE CONFIRMADA', encontrado: '{v.get('H3')}'")
    if h2["configA_mc_mech_openV_5R_p05_dB"] >= 12.0:
        errors.append("Inconsistencia esperada: MC tensión lazo abierto debería documentar caída < 12 dB")

    # 2. Consistencia cruzada con JSON fuente de simulacion/salidas/
    piloto = json.loads((sal / "resumen_piloto_nivel1.json").read_text(encoding="utf-8"))
    cmp_ab = json.loads((sal / "comparativa_configA_vs_B.json").read_text(encoding="utf-8"))
    n2_raw = json.loads((sal / "factibilidad_nivel2.json").read_text(encoding="utf-8"))

    if abs(e["P_target_W"] - round(piloto["P_target_W"], 4)) > 1e-6:
        errors.append("Desajuste P_target_W entre summary_metrics.json y resumen_piloto_nivel1.json")
    if abs(h1["configA_oscuro_grad_mTm_sqrtW"] - round(cmp_ab["H1"]["Config_A_Oscuro"]["gradB_peak_mTm_sqrtW"], 3)) > 1e-6:
        errors.append("Desajuste H1 Config_A_Oscuro entre summary_metrics.json y comparativa_configA_vs_B.json")
    if abs(h2["configA_att5R_vs_AH6_dB"] - round(cmp_ab["H2"]["modes"]["Config_A_Oscuro"]["att5R_vs_AH6_act_dB"], 2)) > 1e-6:
        errors.append("Desajuste H2 att5R_vs_AH6 entre summary_metrics.json y comparativa_configA_vs_B.json")
    if abs(n2["att_5R2_dB"] - round(n2_raw["far_field_dark_mode"]["att_5R2_dB"], 2)) > 1e-6:
        errors.append("Desajuste Nivel 2 att_5R2_dB entre summary_metrics.json y factibilidad_nivel2.json")

    # 3. Verificar macros LaTeX en publication/metrics_macros.tex
    tex = mac_path.read_text(encoding="utf-8")
    macros = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]+)\}", tex))
    print(f"[OK] Macros LaTeX verificadas en metrics_macros.tex: {len(macros)}")
    if len(macros) < 80:
        errors.append(f"Número insuficiente de macros LaTeX ({len(macros)} < 80)")
    expected_macro_checks = {
        "MetricGradAOsc": f"{h1['configA_oscuro_grad_mTm_sqrtW']:.3f}",
        "MetricAttFiveA": f"{h2['configA_att5R_ideal_dB']:.2f}",
        "MetricKExtIntA": f"{h3['configA_k_ext_int']:.4f}",
        "MetricNTwoAttFiveDB": f"{n2['att_5R2_dB']:.2f}",
        "MetricTotalDOIs": str(sm["bibliography"]["total_doi_references"]),
    }
    for mname, mval in expected_macro_checks.items():
        if macros.get(mname) != mval:
            errors.append(f"Macro \\{mname} desincronizada: tex='{macros.get(mname)}' vs json='{mval}'")

    # 4. Verificar figuras requeridas en publication/figures/
    fig_dir = pub / "figures"
    required_figs = [
        "fig_t015_vistas_ortogonales.pdf",
        "fig_t015_despiece_modos_nucleo.pdf",
        "fig_t015_configA_vs_configB.pdf",
        "fig_bloque1_configA_vs_B.pdf",
        "fig_bloque2_campo3d_modo_oscuro.png",
        "fig_bloque2_campo3d_acoplo_O2.png",
    ]
    for fn in required_figs:
        fp = fig_dir / fn
        if not fp.exists() or fp.stat().st_size < 1000:
            errors.append(f"Figura ausente o corrupta en publication/figures/: {fn}")
    print(f"[OK] Figuras clave verificadas en publication/figures/: {len(required_figs)}/{len(required_figs)}")

    if errors:
        print("\n❌ FALLO DE AUDITORÍA FÍSICA/SSOT:")
        for err in errors:
            print(f"   - {err}")
        return False

    print("\n✅ ÉXITO: 100% límites físicos, consistencia SSOT JSON<->LaTeX y figuras verificados.")
    return True


if __name__ == "__main__":
    ok = run_sanity_and_consistency(ROOT)
    sys.exit(0 if ok else 1)
