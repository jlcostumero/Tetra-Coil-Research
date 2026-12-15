# Adversarial Peer Review — Round 2 (Methodology, Fair Baselines, Statistical Robustness & Honest Scope)

- **Manuscript:** `publication/paper_tetra_coil.tex` (Draft v1.1, `TC-2026-01`)
- **Reviewer:** Clean-context read-only subagent `abogado_del_diablo_paper` (`c1e2eb35-68ed-4a14-a73e-e6ccd59888aa`)
- **Date:** 2026-12-15
- **Verdict:** **REVISIÓN MAYOR**

---

## 1. Critical Findings (Must-Fix Blockers)

- **C1 (Headline reversal — denominator artifact in Config. A vs. Config. B MC comparison, L85, L286–287, L305, L351):** `+39.42` vs. `+34.93 dB` were computed against different own-dipolar denominators (`200.81 nT` for Config. A vs. `101.55 nT` for Config. B, `-5.92 dB` offset). In absolute worst-case $p_{95}$ stray field at $5R$, Config. B Hedgehog is `1.820 nT` (`+36.60 dB` vs. common `AH-6`), slightly quieter than Config. A's `2.147 nT` (`+35.17 dB` vs. `AH-6`). Config. A only has a `0.79 dB` smaller relative drop from its own ideal (`2.83` vs. `3.62 dB`). **Action:** Retract `+4.49 dB` MC win; report common-denominator absolute $B_{5R, p95}$ `[nT]` and attenuation vs. `AH-6` for all modes.
- **C2 (Selective suppression / misleading bolding of Config. B & AH-6 wins, L85, L243–252, L258–263, L312–332, L350–351):**
  1. Table 2 bolded `5.995` even though `Config. B Alterno` (`8.615`), `Config. A In-Phase` (`7.797`), and `Config. B Hedgehog` (`6.259`) are higher; `Config. B Dipolar-Z` was omitted.
  2. Unused SSOT macros hid Config. B's H3 wins (`\MetricKExtIntB = 0.0966`, `\MetricModesSpreadBPct = 15.8% > 15%`), plus WPT at `0.25 Ω` (`44.2%` vs. `40.3%`) and `10R` Hedgehog field (`0.0251` vs. `0.0326 nT`).
  3. `AH-6 Active` achieves `+32.7%` higher cavity field (`96.3` vs. `72.6 µT/√W`) at identical `CV = 0.34`, and Config. A's gradient lead over `AH-6` is only `+12.6%`.
- **C3 (Physically colliding baselines mislabeled `>10 mm` in Table 1, L171–176, L393):** Idealized equal-radius XYZ coils (`r=60/85 mm`) intersect (`-1.90 mm` overlap) and `AH-6` (`r=60 mm`, `sep_half=52 mm`) overlaps by `-1.02 mm`; only `AH-2` (`72.6 mm` gap) actually has `>10 mm` clearance. Also replace remaining hand-typed `100\,\text{kHz}` (L85) and `$4.00$` (L289–290).
- **C4 (Ad-hoc `0.05*(dL*dC-1)` phase model, underpowered $N=100/120$ MC, unchecked MC collisions, L85, L216, L278, L307, L366):** Add an explicit $N=1000$ unified MC run with 95% bootstrap CIs and a realistic **phase-jitter sweep** ($\Delta\phi_{\max} \in \{0.1^\circ, 0.5^\circ, 1^\circ, 2^\circ, 5^\circ\}$), note fixed `M_nom` in Open-$V$ MC, and note mechanical corner encroachment ($\sim 1.6\,\text{mm}$) under simultaneous $\pm 0.2\,\text{mm} / \pm 0.5^\circ$ perturbations.
- **C5 (`T-000` preregistration fidelity & system-level baseline fairness, L85, L114–116, L260, L312, L349–351, L386–388):** Restore `T-000`'s preregistered H2 internal-field criterion (`>= 30%`, refutation `< 20%` — which Config. B Hedgehog fails at `19.1%`); separate original `T-000` §2 criteria from Block 0 hardening; remove un-preregistered `corr >= 0.85` claim and report H3 `p05` correlation (`0.993`); explicitly state Open-$V$ H2 failure in Table 3; disclose 8 vs. 3/6/2 channel overhead everywhere and acknowledge missing actively-shielded multi-coil baseline in Limitations.

## 2. Minor Findings

- **M1:** Caveat `m=2` counter-wound return alternative with $5\times$ Dowell/Ferreira proximity-loss factor (`3 -> 15`) and higher inter-layer $C_p$, plus finite enclosed loop area of base radial jumpers.
- **M2:** Add Limitations for 3D solid-wire eddy dipoles ($r_w/\delta = 4.61$), MIMO resonant plant coupling ($k_{\text{ext--ext}} Q = 0.40$ in Config. A, `1.64` in Config. B), and inter-pyramid stray $C_p$ across `1.76 mm`.
- **M3:** Explicitly note Level 2 lacks Monte Carlo tolerance analysis, cavity field/gradient evaluation, and 64-channel thermal/phase-sync verification.
- **M4:** Fix stale `518g`/`173g` bar labels in `comparativa_configA_vs_B.py` (`L379`) and regenerate `fig_bloque1_configA_vs_B.pdf`.
- **M5:** Qualify `+38.00 dB` vs. `AH-6` as **ideal (zero-tolerance)** vs. MC $p_{05}$ (`+35.17 dB` in Config. A / `+36.60 dB` in Config. B Hedgehog).
- **M6:** Report Config. B Hedgehog's `10R` advantage (`0.0251` vs. `0.0326 nT`, `+49.74` vs. `+47.46 dB` vs. AH-6).
- **M7:** Clarify `p05` of attenuation = 95% exceedance = `p95` of stray field (matching `T-000` wording).

---

## 3. Resolution Status (Applied Before Round 3)
- Executed unified **`N=1000` Monte Carlo + phase-jitter sweep** ($\Delta\phi_{\max} \in \{0.1^\circ, 0.5^\circ, 1^\circ, 2^\circ, 5^\circ\}$) with 95% bootstrap CIs and common-denominator absolute $B_{5R,p95}$ `[nT]` (`simulacion/sensibilidad_fase_mc.py` → `simulacion/salidas/sensibilidad_fase_mc.json`), regenerated `fig_bloque1_configA_vs_B.pdf` with exact dynamic copper masses (`522g`/`174g`), updated `engine/build_summary_metrics.py` → `metrics_macros.tex`, and revised `publication/paper_tetra_coil.tex` (Draft v1.2) closing **100% of C1–C5 and M1–M7**.
