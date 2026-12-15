# Adversarial Peer Review — Round 3 (Citations, Prior Art, Claim-to-Evidence Integrity & Anti-Overclaim Audit)

- **Manuscript:** `publication/paper_tetra_coil.tex` (Draft v1.2, `TC-2026-01`) + `publication/references.bib` (43 entries) + all 8 embedded figures
- **Reviewer:** Clean-context read-only subagent `abogado_del_diablo_paper` (`22d9031b-eec6-4351-8e41-21934857185c`)
- **Date:** 2026-12-15
- **Verdict:** **REVISIÓN MAYOR**

---

## 1. Critical Findings (Must-Fix Blockers)

- **C1 (Citation accuracy & author/formula misattributions):**
  1. `sikorski2019bigmag` (BigMag) has **6 mobile coils**, not 8 (L101).
  2. `rosa1908nist` is **sole-authored by E. B. Rosa**, not Rosa & Grover (L202).
  3. Medhurst's (1947) empirical formula was misattributed to `massarini1997tpel` (L213, L392); cite `massarini1997tpel` strictly for analytical cell-based winding capacitance theory and state Medhurst as an empirical lumped upper bound without misattribution.
  4. Separate WPT citations accurately (L99, L101): `kurs2007science` (strongly coupled resonant WPT, uniaxial), `dang2022jestie` (3-axis orthogonal loop OWPT), `jayathurathnage2022tie` (double-toroidal helix OWPT), `park2014tia,jow2013tmag` (planar multi-coil/spiral arrays), and move `ishikawa2016wptc` (single planar fractal loop) to bullet 3.
  5. `ramos2021helmholtz` (L99) is modified Helmholtz/Maxwell 3D microrobot actuation, not triaxial field calibration.
  6. Remove `shamonina2012prb` (MI polaritons, retarded regime) from 100 kHz quasistatic Level 2 dispersion (L368); keep `shamonina2002,solymar2009book`.
- **C2 (BibTeX defects in `publication/references.bib`):**
  1. All 9 patents put corporate assignees in parentheses inside `author`, causing `plainnat` to parse surnames as `Inc)`, `LLC)`, `Corp)`, `MC)` and scramble alphabetical sorting (and `YANKOWITZ`/`PARSCHE` in ALL CAPS).
  2. Decomposed combining Unicode (`kurs2007science` L100), U+2010 hyphens (`mehdaoui2011afm` L206, `zhao2023ietpel` L305), and raw em/en dashes (`L80`, `L196`, `L326`) risk `inputenc[utf8]` issues.
  3. Screaming ALL-CAPS title on `icnirp2010hp` (L359), double braces `{{...}}`, truncated single-page numbers (`syms2006`, `dowell1966piee`, `rosa1908nist`), and `US20210090789A1` mislabeled as granted patent instead of published patent application.
- **C3 (Contradictions between figures, captions, tables, and text):**
  1. Inverted UP/DOWN colors in Fig. 1 caption (L139: orange/copper = UP `+Z`, blue = DOWN `-Z`).
  2. Fig. 5 (`fig_bloque1_configA_vs_B.pdf`) H2 panel mixes denominators, uses stale $N=100$ MC bars (`39.42`/`34.93` dB), and prints `5.99` instead of `6.00` (`5.995`).
  3. Fig. 7 (`h3_frecuencia_H_eta.png`, `h3_temporal_V_I.png`) shows unexplained `64.3%` efficiency peak, unstated $V_{\text{drive}}=12\,\text{V}$ / $R_{\text{load}}=0.25\,\Omega$, and prints `mediana=1.00` instead of `0.998`.
  4. Mathematically false inequality at L269 (`>= 3.3x` vs. Config. B Alterno `160.4/53.8 = 2.98x`).
  5. Table 4 row 1 (L329) pasted baseline Ctrl-$I$ ($\le 0.11^\circ$) instead of dedicated $\mathcal{U}[-0.1^\circ, +0.1^\circ]$ sweep macros.
  6. All 6 matplotlib/vector figures are in Spanish with internal workflow tags (`T-015`, `Bloque 1`, `T-000`) and residual *"fractal"* labels.
- **C4 (Novelty framing & patent IPC precision, L101):**
  - Acknowledge actively-shielded MRI/magnetometry multipolar coils (IPC `G01R 33/385`/`33/3875`) and self-shielded WPT windings in Sec. 1 and `barrido_patentes_ipc.md`, narrowing novelty strictly to single-layer modular air-core Stella Octangula intrinsic hexadecapolar self-shielding without an outer shielding shell. Fix `patent_ep3347968b1` (3D phased array), `G01S` (`US11764469B2`), `H05H` (`US4826646A`), and `A61N1/40` (`US10967195B2`).

## 2. Minor Findings

- Replace remaining hardcoded numbers (`101.6`/`200.8 nT`, `0.2 dB`, `13.9`/`27.8`/`55.6`/`138.9 ns`, `7.3`–`14.5`, `40%`) with SSOT macros.
- Fix physical phrasing on MIMO coupling at L394: $k_{\text{ext--ext}} Q_{\text{ext}} = 0.40$ is normalized mutual reactance $|Z_{ij}|/R_{\text{AC}}$, while reflected resistance scales as $(kQ)^2 \approx 16\%$.
- Fix Table 2 caption (`minimum` for CV; remove stale parenthetical for Focus/Bg).
- Soften *"prove"* $\to$ *"demonstrate"* (L85, L393); note ICNIRP 2010 `1 Hz–100 kHz` ceiling vs. `248.9 kHz` RF band; clarify Polywell uses DC **radial** coils (Config. B Hedgehog analog); clarify Table 1 `R_AC/ch.`, Table 3 ideal AH-6 denominator, and Abstract coil-only normalization; strip CrossRef junk from `santarius1995icops`.

---

## 3. Resolution Status (Applied Before Round 4)
- Updated `engine/sync_crossref_ssot.py` and regenerated clean `publication/references.bib` (43 entries: proper `Last, First` patent authors, LaTeX-safe ASCII/accents, complete page ranges, `A1` labeled as Patent Application, `verify_citations.py --online` 100% PASS).
- Regenerated **all 6 matplotlib/vector figures in clean publication English** (zero internal tags, zero *"fractal"* overclaims, unified $N=1000$ common-denominator H2 bars in Fig. 5, explicit $V_{\text{drive}}=12\,\text{V}$ & $R_{\text{load}}=0.25\,\Omega$ & `0.998` in Fig. 7) via `publication/scripts/regenerar_figuras_paper_en.py`.
- Updated `engine/build_summary_metrics.py` → `metrics_macros.tex` (adding `\MetricPhaseZeroOne...`, `\MetricMinFocusRatioA`, `\MetricEtaFracAZeroTwoFivePct`, `\MetricKQSqMimoAPct`, `\MetricRefDipANt`, `\MetricRefDipBNt`, timing & N2 ratio macros) and revised `publication/paper_tetra_coil.tex` (Draft v1.3) closing **100% of C1–C4 and Minor 1–9**.
