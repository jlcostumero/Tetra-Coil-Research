# Adversarial Peer Review — Round 1 (Physics, Electromagnetics, Mathematical Rigor & Zero-Hand-Typed-Numbers Audit)

- **Manuscript:** `publication/paper_tetra_coil.tex` (Draft v1.0, `TC-2026-01`)
- **Reviewer:** Clean-context read-only subagent `abogado_del_diablo_paper` (`5657ae07-b6b3-4816-b11d-e055712bc27d`)
- **Date:** 2026-12-15
- **Verdict:** **REVISIÓN MAYOR**

---

## 1. Critical Findings (Must-Fix Blockers)

- **C1 (Wrong Level 1 turn count, L128):** Stated `24-turn`; ground truth in `core/geometry_core.py` L542 is **`18` turns** (`pitch = 3.69 mm`).
- **C2 (Three methodological falsehoods in Sec. 3.1, L192):**
  1. Code uses scalar magnitude gradient `grad_magnitude` ($\|\nabla|\mathbf{B}|\|_2$), NOT Frobenius Jacobian $\|\mathbf{J}_B\|_F$.
  2. Grid spacing on $25^3$ grid for $r_{\text{eval}}=35\,\text{mm}$ is $\Delta = 70/24 = 2.92\,\text{mm}$, NOT $0.5\,\text{mm}$.
  3. Focus/Bg is spatial mean $\langle|\mathbf{B}|\rangle_{\text{cav}(r\le r_{\text{eval}})} / \langle|\mathbf{B}|\rangle_{r=2R,\,N=120}$ (`2R = 0.20 m`), NOT peak/RMS at `5R = 0.50 m, N = 60`.
- **C3 (Octahedron inradius geometry error, L126):** For edge $a=100\,\text{mm}$, $a/2 = 50\,\text{mm}$ is the **midradius** (half-edge); the true inscribed sphere radius (face-to-center inradius) is $a/\sqrt{6} = 40.82\,\text{mm}$ (wire-surface clearance radius $42.63\,\text{mm}$).
- **C4 (Inductance solver mismatch in Eq. 1 & Sec. 3.1, L194–199):** `em_core.py` uses **midpoint Riemann subdivision** (`n_sub=4` for $M_{ij}$, `n_sub=6` for $L_i$) and the **exact regularized `arsinh` straight-segment self-integral** (with $\sqrt{|\mathbf{r}_i-\mathbf{r}_j|^2 + r_w^2}$ regularization), NOT Gauss–Legendre quadrature and NOT the asymptotic $\ell\gg r_w$ formula $\ln(2\ell/r_w)-1$ (which turns negative for $\ell\sim r_w$).
- **C5 (Physically incorrect "twisted bifilar return", L185):** A twisted bifilar pair carries zero net axial current and cannot cancel a helical coil's base-to-apex axial current. True physical equivalents are a **single coaxial central return** OR an **even-layer counter-wound helix** whose terminals exit at the base as a twisted pair.
- **C6 (Falsified "zero hand-typed results" claim, L385):** >45 hardcoded numbers in `.tex`, including **8 factually wrong/misrounded table entries** (`XYZ Orig.` Cu `293.0` vs **`346.6 g`**, `XYZ Eq. Vol.` Cu `523.0` vs **`532.6 g`**, `XYZ Thick` `541.0` vs **`540.7 g`**, `XYZ Eq. Vol.` Focus/B/CV `18.4/199.0/0.05` vs **`18.3/199.1/0.04`**, `AH-6` CV `0.35` vs **`0.34`**, `AH-2` `B(5R)` `100.6` vs **`100.5 nT`**) and **9 unjustified `--` table cells** where exact JSON data exist (`Config. B` CVs `0.65`/`0.53`, `XYZ Thick` `51.2`/`310.1`/`0.07`, `AH-2` `78.8`/`0.34`, `Config. B Alterno` MC `+20.61`/`+4.86 dB`).
- **C7 (Double-plus LaTeX macro bug, L342):** `(+\MetricGainGradVsXyzEqm)` and `(+\MetricGainFocusVsXyzEqm)` render as `++59.2%` and `++237.6%`.
- **C8 (Amplitude vs. energy multipole error & unexplained $r^{-5.57}$ slope, L260):** `93.6%` is the **amplitude** fraction in a 1D radial NNLS fit (`99.5%` of field energy $\propto B^2$); the slope bends from $5.95$ to $5.33$ (mean $5.57$) because the residual helical dipole reaches $35.3\%$ of amplitude at $10R$.
- **C9 (Unstated $\le 0.11^\circ$ / $3.1\,\text{ns}$ phase-tracking assumption at $100\,\text{kHz}$ in `Ctrl-I` MC, L300 & Sec. 6):** Must explicitly disclose the sub-degree phase accuracy assumed in `comparativa_configA_vs_B.py` L149 and contrast honestly against DC/low-Hz OctoMag.

## 2. Minor Findings

- **M1:** AH-6 isotropic cavity collapse is **`45.7x`** relative to active AH-6 (`34.5x` relative to Config. A), not `34x` relative to itself.
- **M2:** Disclose Level 2 scaled motif ($a_2 = 60\,\text{mm}$, $10$ turns, $r_w = 0.62\,\text{mm}$, $R_{\text{AC}} = 29.54\,\text{m}\Omega$, $P = 1.89\,\text{W}$), list all **6** Neumann pairs (add `0.00241`), and fix `70x` $\to$ `70.6x` (`71x`).
- **M3:** Unify Table 3 Config. A MC row to one run (`Block 1 N=100`: `+39.42` / `+12.27 dB`, reporting `Block 0 N=120`: `+39.72` / `+11.74 dB` cleanly in the table note) and acknowledge $N=100$--$120$ quantile sampling variance.
- **M4:** Fix Table 2 `Gain vs. XYZ (Grad.)` header semantics; add `XYZ Thick Wire` and `XYZ Eq. Volume` to Table 1; standardize significant figures in Table 3 `B(5R)`.
- **M5:** Change `RK4` $\to$ adaptive Dormand–Prince `RK45`; state $T=20^\circ\text{C}$, $\rho_{\text{Cu}}=1.678\times 10^{-8}\,\Omega\cdot\text{m}$; report nominal $L_{\text{ext}}$, $L_{\text{O2}}$ in Sec. 4.3; phrase `-2.21%` vs `-1.97%` Kelvin shift accurately; distinguish unit-test (`2.41e-6`) vs H3 (`5.80e-6`) RLC energy balance; use *"spherical-mean AC RMS flux density"*; note radial end-to-axis jumpers, reactive voltage isolation, and O-1 seam return in Sec. 2.3; add thermal/ampacity ($\sim 190\,\text{W}$ at $1\,\text{mT}$), solid-vs-Litz wire ($r_w/\delta = 4.61$), and $100\,\text{kHz}$ sub-degree phase-control limitations in Sec. 6.

---

## 3. Resolution Status (Applied Before Round 2)
- All **9 Critical Findings (C1–C9)** and **5 Minor Findings (M1–M5)** resolved in `engine/build_summary_metrics.py`, `publication/metrics_macros.tex`, and `publication/paper_tetra_coil.tex` (Draft v1.1), verified via Tectonic recompilation + `audit/audit_consistency.py` (100% PASS).
