# -*- coding: utf-8 -*-
"""
publication/scripts/regenerar_figuras_paper_en.py — Regenera las 6 figuras analíticas/vectoriales
de `publication/figures/` en inglés limpio de publicación (sin etiquetas internas T-015/Bloque 1,
sin etiquetas 'fractal', usando el MC unificado N=1000 en denominador común AH-6 en Fig. 5,
y con V_drive=12 V / R_load=0.25 Ohm / mediana=0.998 explícitos en Fig. 7).
"""

import json
import os
import sys
from pathlib import Path
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent.parent
SIM_DIR = ROOT / "simulacion"
PUB_FIG = ROOT / "publication" / "figures"
SALIDAS = SIM_DIR / "salidas"
for p in (str(ROOT), str(SIM_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.geometry_core import build_nivel1_stella8
from generar_diagramas_t015 import (
    COL_UP, COL_DN, COL_OCT, COL_O2_UP, COL_O2_DN,
    build_config_b_radial_pyramids, iso_project, draw_octahedron_edges, check_simetrias,
)
from piloto_nivel1 import h3_ac_coupling, F_NOM
from em_core import build_nivel1_coils


def make_fig1_orthogonal_en(asm):
    OCT_HALF_Z_MM, _ = check_simetrias(asm)
    plt.rcParams.update({"font.size": 8.5, "axes.grid": True, "grid.alpha": 0.2})
    fig, axes = plt.subplots(2, 2, figsize=(12, 10.2))

    p_xy = lambda pts: (np.asarray(pts)[:, 0] * 1e3, np.asarray(pts)[:, 1] * 1e3)
    p_xz = lambda pts: (np.asarray(pts)[:, 0] * 1e3, np.asarray(pts)[:, 2] * 1e3)
    p_yz = lambda pts: (np.asarray(pts)[:, 1] * 1e3, np.asarray(pts)[:, 2] * 1e3)
    p_iso = lambda pts: iso_project(pts, azim_deg=36.0, elev_deg=23.0)[:2]

    views = [
        (axes[0, 0], "A) XY Plan View (+Z toward viewer)", "X [mm]", "Y [mm]", p_xy),
        (axes[0, 1], "B) XZ Elevation (all turns coplanar with XY)", "X [mm]", "Z [mm]", p_xz),
        (axes[1, 0], "C) YZ Elevation (C3v symmetry, no y -> -y mirror)", "Y [mm]", "Z [mm]", p_yz),
        (axes[1, 1], "D) 3D Isometric View (Level 1 Config. A, Mode O-0)", "u_iso [mm]", "v_iso [mm]", p_iso),
    ]

    for ax, title, xl, yl, pfn in views:
        draw_octahedron_edges(ax, asm.octahedra[0], pfn, color="#333333", lw=1.1, ls="--", alpha=0.65)
        for p in asm.pyramids:
            col = COL_UP if p.subred == "A" else COL_DN
            u, v = pfn(p.winding_pts)
            ax.plot(u, v, color=col, lw=0.75, alpha=0.88, zorder=3)
            for r0, r1 in p.frame_ribs:
                ru, rv = pfn([r0, r1])
                ax.plot(ru, rv, color="#222222", lw=0.7, alpha=0.45, zorder=2)
        ax.set_aspect("equal")
        ax.set_xlabel(xl)
        ax.set_ylabel(yl)
        ax.set_title(title, fontweight="bold")
        ax.set_xlim(-125, 125)
        ax.set_ylim(-125, 125)

    ax0 = axes[0, 0]
    ax0.add_patch(plt.Circle((0, 0), 35.0, fill=False, edgecolor="#2e8b57", ls=":", lw=1.2))
    ax0.annotate("Open cavity\nr < 35 mm (inradius 40.8 mm)", xy=(25, 25), xytext=(44, 82),
                 fontsize=7.3, color="#1e6b40",
                 arrowprops=dict(arrowstyle="->", color="#1e6b40", lw=0.9))
    ax0.annotate("", xy=(-50, -108), xytext=(50, -108), arrowprops=dict(arrowstyle="<->", color="k", lw=1.0))
    ax0.text(0, -116, "a = 100.0 mm (unit cell edge)", ha="center", va="top", fontsize=7.5)

    ax1 = axes[0, 1]
    ax1.annotate("", xy=(95, -103), xytext=(95, 103), arrowprops=dict(arrowstyle="<->", color="k", lw=1.0))
    ax1.text(99, 0, "H_tot = 206 mm\n(8 pyramids)", rotation=90, va="center", ha="left", fontsize=7.3)
    ax1.text(-118, 92, "4 UP (+Z, CCW)\n4 DOWN (-Z, CW)\nDihedral = 70.5288 deg\nCell margin = 1.76 mm\nWire gap = 8.12 mm",
             fontsize=7.2, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#aaaaaa", alpha=0.92))

    ax2 = axes[1, 0]
    ax2.text(122, -122, "No y -> -y mirror: assembly has C3v symmetry\n(120 deg Z rotation + x -> -x mirror).\nYZ elevation asymmetry is geometrically exact.",
             ha="right", va="bottom", fontsize=7.0, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#aaaaaa", alpha=0.92))
    ax2.annotate("", xy=(-95, -OCT_HALF_Z_MM), xytext=(-95, OCT_HALF_Z_MM),
                 arrowprops=dict(arrowstyle="<->", color="#2e8b57", lw=1.0))
    ax2.text(-99, 0, f"Central octahedron\ndz = {2*OCT_HALF_Z_MM:.1f} mm", rotation=90, va="center", ha="right",
             fontsize=7.2, color="#1e6b40")

    handles = [
        Line2D([0], [0], color=COL_UP, lw=2.0, label="Sublattice A: 4 UP pyramids (+Z, CCW, copper/orange)"),
        Line2D([0], [0], color=COL_DN, lw=2.0, label="Sublattice B: 4 DOWN pyramids (-Z, CW, blue)"),
        Line2D([0], [0], color="#333333", lw=1.2, ls="--", label="Central octahedral cavity (a = 100 mm)"),
    ]
    axes[1, 1].legend(handles=handles, loc="lower left", fontsize=7.3, framealpha=0.92)

    fig.suptitle("Orthogonal & Isometric Projections — Level 1 Config. A (Coaxial XY Stella Octangula)",
                 fontsize=11.5, fontweight="bold", y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.98])
    fig.savefig(PUB_FIG / "fig_t015_vistas_ortogonales.pdf")
    fig.savefig(PUB_FIG / "fig_t015_vistas_ortogonales.svg")
    plt.close(fig)


def make_fig2_modes_en(asm):
    plt.rcParams.update({"font.size": 8.5, "axes.grid": True, "grid.alpha": 0.2})
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 8.2))
    p_iso = lambda pts: iso_project(pts, azim_deg=35.0, elev_deg=24.0)[:2]
    p_xz = lambda pts: (np.asarray(pts)[:, 0] * 1e3, np.asarray(pts)[:, 2] * 1e3)

    modes = [
        ("Mode O-0: Open Hollow Cavity\n(100% free air, cell margin 1.76 mm)", "O0"),
        ("Mode O-1: Central Octahedral Coil\n(1 horizontal XY coil, margin 10.58 mm)", "O1"),
        ("Mode O-2: 8 Nested a/2 Sub-Tetrahedra\n(4 UP + 4 DOWN in XY, margin 1.39 mm)", "O2"),
    ]
    for col_i, (title, mtag) in enumerate(modes):
        for row_i, (pfn, rlabel, lim) in enumerate([(p_iso, "3D Isometric [mm]", 118), (p_xz, "XZ Elevation [mm]", 118)]):
            ax = axes[row_i, col_i]
            for p in asm.pyramids:
                c = COL_UP if p.subred == "A" else COL_DN
                u, v = pfn(p.winding_pts)
                ax.plot(u, v, color=c, lw=0.55, alpha=0.35 if mtag != "O0" else 0.80)
            draw_octahedron_edges(ax, asm.octahedra[0], pfn, color="#333333", lw=1.1, ls="--", alpha=0.7)

            if mtag == "O0":
                ax.add_patch(plt.Circle((0, 0), 35.0, fill=True, fc="#2e8b57", alpha=0.12, ec="#2e8b57", ls=":", lw=1.3))
                ax.text(0, 0, "Open cavity\nr < 35 mm", ha="center", va="center", fontsize=7.5,
                        color="#1e6b40", fontweight="bold",
                        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#2e8b57", alpha=0.90), zorder=6)
            elif mtag == "O1":
                u, v = pfn(asm.octahedra[0].coil_windings[0])
                ax.plot(u, v, color=COL_OCT, lw=1.3, alpha=0.95, zorder=5)
                ax.text(0, -108, "14 turns | r_w = 0.85 mm | seam return", ha="center", fontsize=7.2, color="#1e6b40")
            elif mtag == "O2":
                for sp in asm.o2_inner_subtets:
                    sc = COL_O2_UP if sp.subred == "A" else COL_O2_DN
                    u, v = pfn(sp.winding_pts)
                    ax.plot(u, v, color=sc, lw=0.9, alpha=0.92, zorder=5)
                ax.text(0, -108, "8 coils (a/2 = 50 mm) | r_w = 0.58 mm | k_max = 0.0959", ha="center", fontsize=7.2, color="#8a3b00")

            ax.set_aspect("equal")
            ax.set_xlim(-lim, lim)
            ax.set_ylim(-lim, lim)
            if row_i == 0:
                ax.set_title(title, fontweight="bold", fontsize=9)
            if col_i == 0:
                ax.set_ylabel(rlabel)
            if row_i == 1:
                ax.set_xlabel("X [mm]")

    fig.suptitle("Exploded View of Modular Central Cavity Configurations (Modes O-0, O-1, and O-2)",
                 fontsize=11.5, fontweight="bold", y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(PUB_FIG / "fig_t015_despiece_modos_nucleo.pdf")
    fig.savefig(PUB_FIG / "fig_t015_despiece_modos_nucleo.svg")
    plt.close(fig)


def make_fig3_ab_en(asm, rad_specs):
    plt.rcParams.update({"font.size": 8.5, "axes.grid": True, "grid.alpha": 0.2})
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.6))
    p_iso = lambda pts: iso_project(pts, azim_deg=35.0, elev_deg=23.0)[:2]

    for ax, specs, title, note in [
        (axes[0], asm.pyramids,
         "Config. A — Coaxial Vertical XY (+Z / -Z)\nAll helical turns coplanar with XY",
         "4 UP (+Z, CCW) + 4 DOWN (-Z, CW)\nCell margin 1.76 mm | Wire gap 8.12 mm"),
        (axes[1], rad_specs,
         "Config. B — Radial 8-Diagonal Variant\nTurns parallel to the 8 octahedral faces",
         "8 radial axes (±1, ±1, ±1)/sqrt(3)\nSame 8 cells & Cu mass | Wire gap 10.03 mm"),
    ]:
        draw_octahedron_edges(ax, asm.octahedra[0], p_iso, color="#333333", lw=1.0, ls="--", alpha=0.6)
        for p in specs:
            col = COL_UP if p.subred == "A" else COL_DN
            u, v = p_iso(p.winding_pts)
            ax.plot(u, v, color=col, lw=0.8, alpha=0.88)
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

    fig.suptitle("Architectural Comparison: Config. A (Coaxial XY) vs. Config. B (Radial 8-Diagonal)",
                 fontsize=11.5, fontweight="bold", y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(PUB_FIG / "fig_t015_configA_vs_configB.pdf")
    fig.savefig(PUB_FIG / "fig_t015_configA_vs_configB.svg")
    plt.close(fig)


def make_fig5_cmp_ab_en():
    res = json.loads((SALIDAS / "comparativa_configA_vs_B.json").read_text(encoding="utf-8"))
    mc1k = json.loads((SALIDAS / "sensibilidad_fase_mc.json").read_text(encoding="utf-8"))

    plt.rcParams.update({"font.size": 8.5, "axes.grid": True, "grid.alpha": 0.25})
    fig, ax = plt.subplots(2, 2, figsize=(12.5, 8.4))
    h1 = res["H1"]
    h2 = res["H2"]["modes"]
    h3 = res["H3"]

    keys = ["Config_A_Oscuro", "Config_B_Hedgehog", "Config_B_Alterno", "XYZ_igual_masa", "AH6_activo_m0", "AH2_Z_m0"]
    short = ["Config. A\nDark", "Config. B\nHedgehog", "Config. B\nAlterno",
             "XYZ\neq. mass", "AH-6\nactive m=0", "AH-2\naxial m=0"]
    labels = [f"{nm}\n({h1[k]['copper']['n_coils']}ch, {round(h1[k]['copper']['copper_mass_g'])}g)"
              for nm, k in zip(short, keys)]
    cols = ["#1f77b4", "#ff7f0e", "#d62728", "#7f7f7f", "#2ca02c", "#9467bd"]

    # (0,0) H1 Peak scalar gradient
    gvals = [h1[k]["gradB_peak_mTm_sqrtW"] for k in keys]
    b0 = ax[0, 0].bar(labels, gvals, color=cols, edgecolor="k", lw=0.45)
    for b, val in zip(b0, gvals):
        ax[0, 0].text(b.get_x() + b.get_width() / 2, b.get_height(), f"{val:.2f}",
                      ha="center", va="bottom", fontsize=7.5)
    ax[0, 0].set_ylabel(r"$\|\nabla |\mathbf{B}|\|_{\mathrm{peak}} / \sqrt{P}$ [mT/m/W$^{1/2}$]")
    ax[0, 0].set_title(r"H1: Open-Cavity Gradient ($r < 35$ mm, equal $I^2 R_{\mathrm{AC}}$)")
    ax[0, 0].set_ylim(0, max(gvals) * 1.2)

    # (0,1) H1 Focus/Background contrast
    fvals = [h1[k]["focus_contrast"] for k in keys]
    b1 = ax[0, 1].bar(labels, fvals, color=cols, edgecolor="k", lw=0.45)
    for b, val in zip(b1, fvals):
        ax[0, 1].text(b.get_x() + b.get_width() / 2, b.get_height(), f"{val:.1f}x",
                      ha="center", va="bottom", fontsize=7.5)
    ax[0, 1].set_ylabel(r"Focus/Background Contrast $\langle|\mathbf{B}|\rangle_{\mathrm{cav}}/\langle|\mathbf{B}|\rangle_{2R}$")
    ax[0, 1].set_title(r"H1: Spatial Focus-to-Background Contrast ($2R = 0.20$ m)")
    ax[0, 1].set_ylim(0, max(fvals) * 1.2)

    # (1,0) H2 Unified N=1000 COMMON-DENOMINATOR comparison (dB vs ideal AH-6 at 5R)
    mkeys = ["Config_A_Oscuro", "Config_B_Hedgehog", "Config_B_Alterno"]
    mlabels = ["Config. A\nCoaxial Dark", "Config. B\nHedgehog", "Config. B\nAlterno"]
    x2 = np.arange(len(mkeys))
    w = 0.26
    v_ideal_ah6 = [h2[m]["att5R_vs_AH6_act_dB"] for m in mkeys]
    v_mc_ah6 = [mc1k[m]["ctrlI_legacy_011deg"]["att_ah6_p05_dB"]["est"] for m in mkeys]
    v_ov_ah6 = [mc1k[m]["openV_lazo_abierto"]["att_ah6_p05_dB"]["est"] for m in mkeys]

    ba = ax[1, 0].bar(x2 - w, v_ideal_ah6, width=w, label="Ideal vs. AH-6 (5R)", color="#1f77b4", edgecolor="k", lw=0.4)
    bb = ax[1, 0].bar(x2, v_mc_ah6, width=w, label="MC Ctrl-I p05 vs. AH-6 (N=1000)", color="#2ca02c", edgecolor="k", lw=0.4)
    bc = ax[1, 0].bar(x2 + w, v_ov_ah6, width=w, label="MC Open-V p05 vs. AH-6 (N=1000)", color="#d62728", edgecolor="k", lw=0.4)
    for bars in (ba, bb, bc):
        for b in bars:
            ax[1, 0].text(b.get_x() + b.get_width() / 2, b.get_height(), f"{b.get_height():.1f}",
                          ha="center", va="bottom", fontsize=7.0)
    ax[1, 0].set_xticks(x2)
    ax[1, 0].set_xticklabels(mlabels)
    ax[1, 0].set_ylabel("5R Attenuation vs. Common AH-6 [dB]")
    ax[1, 0].set_title(r"H2: Common-Denominator Far-Field Suppression (N=1000 MC)")
    ax[1, 0].legend(fontsize=7.2, loc="upper right")
    ax[1, 0].set_ylim(0, max(v_ideal_ah6) * 1.25)

    # (1,1) H3 Config A vs Config B to nested a/2 O-2
    metrics_h3 = [r"$100 \times k_{\mathrm{ext-int}}$", r"$100 \times k_{\mathrm{ext-ext}}$",
                  "Isolation\nratio", "Co-res.\nspread [%]", r"$\eta_{\mathrm{co}}$" + "\n(0.10 Ω) [%]"]
    ha = h3["Config_A_to_O2"]
    hb = h3["Config_B_to_O2"]
    va = [ha["k_ext_int_max"] * 100, ha["k_ext_ext_max"] * 100, ha["isolation_ratio"],
          ha["coresonant_modes_spread_pct"], ha["eta_co_max"]["R_0.10Ohm_pct"]]
    vb = [hb["k_ext_int_max"] * 100, hb["k_ext_ext_max"] * 100, hb["isolation_ratio"],
          hb["coresonant_modes_spread_pct"], hb["eta_co_max"]["R_0.10Ohm_pct"]]
    x3 = np.arange(len(metrics_h3))
    w3 = 0.36
    b3a = ax[1, 1].bar(x3 - w3 / 2, va, width=w3, label="Config. A (Coaxial XY)", color="#1f77b4", edgecolor="k", lw=0.4)
    b3b = ax[1, 1].bar(x3 + w3 / 2, vb, width=w3, label="Config. B (Radial)", color="#ff7f0e", edgecolor="k", lw=0.4)
    for bars in (b3a, b3b):
        for b in bars:
            ax[1, 1].text(b.get_x() + b.get_width() / 2, b.get_height(), f"{b.get_height():.1f}",
                          ha="center", va="bottom", fontsize=7.2)
    ax[1, 1].set_xticks(x3)
    ax[1, 1].set_xticklabels(metrics_h3)
    ax[1, 1].set_ylabel("Metric Value")
    ax[1, 1].set_title("H3: AC Coupling to Nested a/2 Sub-Tetrahedra (O-2)")
    ax[1, 1].legend(fontsize=7.5)
    ax[1, 1].set_ylim(0, max(va + vb) * 1.2)

    fig.suptitle("Level 1 Quantitative Comparison: Config. A (Coaxial XY) vs. Config. B (Radial) and Baselines",
                 fontsize=11.5, fontweight="bold", y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(PUB_FIG / "fig_bloque1_configA_vs_B.pdf")
    fig.savefig(PUB_FIG / "fig_bloque1_configA_vs_B.svg")
    plt.close(fig)


def make_fig7_h3_en():
    ext, _, o2 = build_nivel1_coils()
    h3 = h3_ac_coupling(ext, o2, F_NOM)
    plt.rcParams.update({"font.size": 8.5, "axes.grid": True, "grid.alpha": 0.25})

    # Frequency response & efficiency (V_drive = 12 V peak, R_load = 0.25 Ohm)
    fig, ax = plt.subplots(2, 2, figsize=(11.5, 7.2))
    ax[0, 0].plot(h3["freqs_frac_Hz"] / 1e3, h3["Vload_frac_V"], color="#1f77b4", lw=1.5)
    for fp in h3["peaks_frac_Hz"]:
        ax[0, 0].axvline(fp / 1e3, color="r", ls="--", lw=0.9, alpha=0.7)
    ax[0, 0].set_xlabel("Frequency [kHz]")
    ax[0, 0].set_ylabel(r"$|V_{\mathrm{load, O2}}|$ [V peak]")
    ax[0, 0].set_title(
        f"H3-A: Geometric Dual-Band (uniform C, V_drive=12 V) | df/f0={h3['df_frac_rel']*100:.1f}%"
    )

    ax[0, 1].plot(h3["freqs_frac_Hz"] / 1e3, h3["eta_frac"] * 100.0, color="#2ca02c", lw=1.5)
    ax[0, 1].set_xlabel("Frequency [kHz]")
    ax[0, 1].set_ylabel(r"Efficiency $\eta = P_{\mathrm{load}}/P_{\mathrm{in}}$ [%]")
    ax[0, 1].set_title(
        f"H3-A: Dual-Band Efficiency (max {h3['eta_frac_max']*100:.1f}%, R_load={h3['R_load_WPT_ohm']} Ohm)"
    )

    ax[1, 0].plot(h3["freqs_co_Hz"] / 1e3, h3["Vload_co_V"], color="#9467bd", lw=1.5)
    for fp in h3["peaks_co_Hz"]:
        ax[1, 0].axvline(fp / 1e3, color="r", ls="--", lw=0.9, alpha=0.7)
    ax[1, 0].set_xlabel("Frequency [kHz]")
    ax[1, 0].set_ylabel(r"$|V_{\mathrm{load, O2}}|$ [V peak]")
    ax[1, 0].set_title(
        f"H3-B: Co-Resonant 100 kHz (R_load={h3['R_load_WPT_ohm']} Ohm) | Eigenmode spread {h3['modes_spread_rel']*100:.1f}%"
    )

    ax[1, 1].plot(h3["freqs_co_Hz"] / 1e3, h3["eta_co"] * 100.0, color="#d62728", lw=1.5)
    ax[1, 1].set_xlabel("Frequency [kHz]")
    ax[1, 1].set_ylabel(r"Efficiency $\eta = P_{\mathrm{load}}/P_{\mathrm{in}}$ [%]")
    ax[1, 1].set_title(
        f"H3-B: Co-Resonant WPT Efficiency (max {h3['eta_co_max']*100:.1f}%, R_load={h3['R_load_WPT_ohm']} Ohm)"
    )
    fig.tight_layout()
    fig.savefig(PUB_FIG / "h3_frecuencia_H_eta.png", dpi=160)
    plt.close(fig)

    # Time-domain waveforms
    p_ext = h3["pair_max_k"]["ext_idx"]
    p_o2 = h3["pair_max_k"]["o2_local_idx"]
    ext_id = h3["pair_max_k"]["ext_id"]
    o2_id = h3["pair_max_k"]["o2_id"]
    sw = h3["sw_channels"]

    fig, ax = plt.subplots(3, 2, figsize=(12, 8.8))
    ax[0, 0].plot(h3["t_sine"] * 1e3, h3["i_ext_sine"][p_ext], label=f"Active {ext_id} [A]", lw=1.2)
    ax[0, 0].plot(h3["t_sine"] * 1e3, h3["i_o2_sine"][p_o2], label=f"Passive {o2_id} [A]", lw=1.2)
    ax[0, 0].set_title("H3(a) 100 kHz Sinusoidal Drive (V_drive = 12 V peak): I(t)")
    ax[0, 0].set_xlabel("Time [ms]")
    ax[0, 0].set_ylabel("Current [A]")
    ax[0, 0].legend(fontsize=7.5)

    ax[0, 1].plot(h3["t_sine"] * 1e3, h3["i_o2_sine"][p_o2] * h3["R_load_WPT_ohm"],
                  color="#2ca02c", label=f"V_load {o2_id} (R={h3['R_load_WPT_ohm']} Ohm)", lw=1.2)
    ax[0, 1].set_title("H3(a) Induced Voltage on Passive Nested O-2 Load")
    ax[0, 1].set_xlabel("Time [ms]")
    ax[0, 1].set_ylabel("Voltage [V]")
    ax[0, 1].legend(fontsize=7.5)

    t0_ms = h3["t0_ring_s"] * 1e3
    ax[1, 0].plot(h3["t_ring"] * 1e3, h3["i_ext_ring"][p_ext], label=f"Active {ext_id}", lw=1.0)
    ax[1, 0].plot(h3["t_ring"] * 1e3, h3["i_o2_ring"][p_o2], label=f"Passive {o2_id}", lw=1.0)
    ax[1, 0].axvline(t0_ms, color="k", ls="--", lw=1.0, label=f"Cutoff t0 = {t0_ms:.2f} ms")
    ax[1, 0].set_title("H3(b) Ring-Down: Coupled Resonant Energy Exchange")
    ax[1, 0].set_xlabel("Time [ms]")
    ax[1, 0].set_ylabel("Current [A]")
    ax[1, 0].legend(fontsize=7.5)

    ax[1, 1].plot(h3["t_ring"] * 1e3, np.abs(h3["i_o2_ring"][p_o2]), color="#d62728", lw=1.0)
    ax[1, 1].axvline(t0_ms, color="k", ls="--", lw=1.0)
    ax[1, 1].set_title(
        f"H3(b) |I_O2(t)| Ring-Down (MC ±2% corr: med={h3['beat_stability_corr_median']:.3f}, p05={h3['beat_stability_corr_p05']:.3f})"
    )
    ax[1, 1].set_xlabel("Time [ms]")
    ax[1, 1].set_ylabel("|I| [A]")

    ax[2, 0].plot(h3["t_sw"] * 1e3, h3["i_ext_sw"][sw["ext_up"]], label="ext UP", lw=1.0)
    ax[2, 0].plot(h3["t_sw"] * 1e3, h3["i_ext_sw"][sw["ext_dn"]], label="ext DOWN", lw=1.0)
    ax[2, 0].set_title("H3(c) Sequential Switching (UP -> DOWN -> O2_UP -> O2_DN)")
    ax[2, 0].set_xlabel("Time [ms]")
    ax[2, 0].set_ylabel("Exterior Current [A]")
    ax[2, 0].legend(fontsize=7.5)

    ax[2, 1].plot(h3["t_sw"] * 1e3, h3["i_o2_sw"][sw["o2_up_local"]], label="O-2 UP", lw=1.0)
    ax[2, 1].plot(h3["t_sw"] * 1e3, h3["i_o2_sw"][sw["o2_dn_local"]], label="O-2 DOWN", lw=1.0)
    ax[2, 1].set_title("H3(c) Induced Response in Nested a/2 Sub-Tetrahedra (O-2)")
    ax[2, 1].set_xlabel("Time [ms]")
    ax[2, 1].set_ylabel("O-2 Current [A]")
    ax[2, 1].legend(fontsize=7.5)

    fig.tight_layout()
    fig.savefig(PUB_FIG / "h3_temporal_V_I.png", dpi=160)
    plt.close(fig)


import struct


def strip_png_metadata(png_path: Path) -> bool:
    """Elimina cualquier chunk eXIf, tEXt, iTXt o zTXt de un PNG (cero EXIF ni rutas locales)."""
    data = png_path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    out = bytearray(data[:8])
    pos = 8
    stripped = False
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk_end = pos + 12 + ln
        if ctype in (b"eXIf", b"tEXt", b"iTXt", b"zTXt"):
            stripped = True
        else:
            out.extend(data[pos:chunk_end])
        pos = chunk_end
    if stripped:
        png_path.write_bytes(bytes(out))
    return stripped


def main():
    asm = build_nivel1_stella8()
    rad_specs = build_config_b_radial_pyramids(asm)
    make_fig1_orthogonal_en(asm)
    make_fig2_modes_en(asm)
    make_fig3_ab_en(asm, rad_specs)
    make_fig5_cmp_ab_en()
    make_fig7_h3_en()
    n_stripped = 0
    for folder in (PUB_FIG, SALIDAS, ROOT / "cad_blender" / "renders"):
        if folder.exists():
            for png in folder.glob("*.png"):
                if strip_png_metadata(png):
                    n_stripped += 1
    print(f"[OK] Todas las 6 figuras regeneradas en ingles limpio; metadatos/EXIF purgados en {n_stripped} PNGs.")


if __name__ == "__main__":
    main()
