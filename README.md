# Self-Shielded Stella Octangula Coil Array (`TC-2026-01`)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25249330.svg)](https://doi.org/10.5281/zenodo.25249330)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0009--6913--6954-A6CE39)](https://orcid.org/0009-0009-6913-6954)
[![License: CC BY 4.0](https://img.shields.io/badge/Paper-CC--BY--4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![License: MIT](https://img.shields.io/badge/Code-MIT-blue.svg)](https://opensource.org/licenses/MIT)

**Far-Field Suppression with an Open Working Cavity and Current-Control Requirements**

*Independent Applied Electromagnetics Study (TRL 2–3, Theoretical & Numerical) — Open-Access Defensive Publication*
**Author:** José Luis Costumero Burgos ([ORCID: 0009-0009-6913-6954](https://orcid.org/0009-0009-6913-6954))
**Canonical Concept DOI (all versions):** [https://doi.org/10.5281/zenodo.25249330](https://doi.org/10.5281/zenodo.25249330) *(v1.0.1 PDFs: [`10.5281/zenodo.25249539`](https://doi.org/10.5281/zenodo.25249539) · v1.0.0 code archive: [`10.5281/zenodo.25249331`](https://doi.org/10.5281/zenodo.25249331))*

---

## Overview

This repository contains the complete, reproducible Single-Source-of-Truth (SSOT) geometry engine, analytical electromagnetic and AC circuit solvers, independent zero-shared-code verification scripts, Monte Carlo tolerance/phase-jitter audits, Blender 3D field-line visualization scripts, datasets, and LaTeX source for Working Paper **TC-2026-01**:

- **Canonical Paper (English, PDF):** [`publication/paper_tetra_coil.pdf`](publication/paper_tetra_coil.pdf) ([LaTeX source](publication/paper_tetra_coil.tex))
- **Spanish Edition (PDF):** [`publication/translations/es/paper_tetra_coil_es.pdf`](publication/translations/es/paper_tetra_coil_es.pdf) ([Executive Summary ES](publication/resumen_ejecutivo_es.md))
- **Data Dictionary:** [`publication/data_dictionary.md`](publication/data_dictionary.md)
- **Cryptographic Reproducibility Manifest (SHA-256):** [`publication/manifest.json`](publication/manifest.json)

### Key Quantitative Findings (100 kHz, Equal Coil-Only AC Dissipation $P = 0.6697\text{ W}$)

- **Hexadecapolar Far-Field Cancellation (H2 — Confirmed with Control & Return Requirements):** Antiparallel Dark-Mode excitation ($4\text{ UP }+Z\text{ [CCW]} + 4\text{ DOWN }-Z\text{ [CW]}$) suppresses the net dipole by **99.94%**, producing $r^{-5.57}$ decay at $5R$ ($+42.25\text{ dB}$ vs. in-phase dipolar mode; $+38.00\text{ dB}$ ideal and $+35.04\text{ dB}$ at $p_{95}$ over $N=1000$ Monte Carlo trials vs. active 6-coil anti-Helmholtz AH-6).
- **Mandatory Engineering Requirements:**
  1. **Closed-loop per-channel current & phase control:** open-loop voltage drive fails H2 ($p_{05} = +11.23\text{ dB} < 12\text{ dB}$), while closed-loop current control with $\pm 2.0^\circ$ phase jitter retains $+35.8\text{ dB}$.
  2. **Central coaxial current return inside each pyramid:** an outer-edge straight return collapses $5R$ attenuation from $+42.25\text{ dB}$ to $+29.33\text{ dB}$.
- **Coaxial XY (Config. A) vs. Radial 8-Diagonal (Config. B):** Although radial *Hedgehog* has slightly lower raw $5R$ field ($1.200$ vs. $1.551\text{ nT}$), it collapses its cavity field to $19.1\%$. Config. A preserves **$4.1\times$ stronger useful cavity flux density** ($72.6$ vs. $17.7\ \mu\text{T}/\sqrt{\text{W}}$), **$3.3\times$ higher focus contrast** ($160.4\times$), and **$4.1\times$ better inter-channel isolation** ($9.8\times$).
- **Active/Passive Nested Coupling (H3 — Partially Confirmed):** Strong coupling to nested $a/2$ sub-tetrahedra ($k_{\text{ext--int}} = 0.0959$, $\eta_{\max} = 47.2\%$ at $R_{\text{load}} = 0.10\ \Omega$), while the $+149.3\%$ dual-band separation ($99.6$ vs. $248.9\text{ kHz}$) is geometric rather than coupling-induced mode splitting ($12.3\% < 15\%$).
- **Explicit Limitations:** Tight $1.39\text{–}1.76\text{ mm}$ cell-wall clearances (vs. $10.03\text{ mm}$ in radial Config. B), superiority of triaxial XYZ cages in uniform fields, filamentary $Y=0$ inductance model without distributed $C_p$, and absence of benchtop experimental validation (deferred to companion Document 2).

---

## Repository Structure

```text
.
├── core/                  # Single-Source-of-Truth 3D coil geometry (Level 1 & Level 2)
├── config/                # Frozen geometry specs & simulation case definitions (YAML)
├── simulacion/            # Analytical Biot-Savart / Neumann / AC-loss solvers & outputs (CSV/JSON/MD)
├── engine/                # CrossRef DOI sync & deterministic JSON -> LaTeX macro generator
├── tests/                 # Deterministic unit tests (geometry & analytical EM/AC math)
├── audit/                 # Citation verifier, sanity limits, SHA-256 manifest & adversarial reviews
├── cad_blender/scripts/   # Reproducible Blender 3D Biot-Savart field-line rendering script
├── docs/                  # Preregistration protocol (T-000)
├── kb/                    # Master physical parameters & verified bibliographic sources (YAML)
├── publication/           # Camera-ready PDFs (EN/ES), LaTeX sources, figures, macros & manifest.json
├── requirements.txt       # Exact Python package versions
├── CITATION.cff           # Machine-readable citation metadata
├── .zenodo.json           # Zenodo archival metadata
└── LICENSE                # Multi-license terms (MIT / CC-BY-4.0 / CC0-1.0)
```

---

## Reproducing All Results

### 1. Environment Setup (Python 3.10+)

```bash
python3 -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run Deterministic Unit Tests & Integrity Checks

```bash
# Geometry SSOT (exact dihedral 70.5288 deg, zero collisions, clearances)
python3 tests/test_geometry_core.py

# Analytical EM/AC math (Biot-Savart, Neumann convergence, Bessel+Ferreira R_AC, ODE energy balance)
python3 tests/test_math_formulas.py

# Physical sanity limits & LaTeX macro synchronization
python3 audit/verify_sanity_limits.py

# Cryptographic SHA-256 integrity verification
python3 audit/generate_manifest.py --verify
```

### 3. Re-run Electromagnetic Simulations & Figures

```bash
# Level 1 pilot (H1, H2, H3)
python3 simulacion/piloto_nivel1.py

# Adversarial pilot audit (equal-mass XYZ, AH-6/AH-2 zero-dipole baselines, multipole fit)
python3 simulacion/auditoria_piloto.py

# Config. A (Coaxial XY) vs. Config. B (Radial 8-Diagonal) benchmark
python3 simulacion/comparativa_configA_vs_B.py

# Unified N=1000 Monte Carlo tolerance & 100 kHz phase-jitter budget
python3 simulacion/sensibilidad_fase_mc.py

# 3D Biot-Savart streamlines & bounded Level 2 (64+14) feasibility check
python3 simulacion/generar_bloque2_campos_y_n2.py

# Vector orthographic/exploded diagrams (T-015) and publication figures
python3 simulacion/generar_diagramas_t015.py
python3 publication/scripts/regenerar_figuras_paper_en.py

# Rebuild SSOT summary_metrics.json and publication/metrics_macros.tex
python3 engine/build_summary_metrics.py
```

### 4. Recompile the LaTeX Manuscript

Any standard TeX distribution (`pdflatex` + `bibtex`) or `tectonic` can compile `publication/paper_tetra_coil.tex` from the `publication/` directory:

```bash
cd publication
tectonic -X compile paper_tetra_coil.tex
```

---

## Licensing & Intellectual Property

This work is released as an **open-access defensive publication** (no patent or utility model is sought on this theoretical/numerical architecture). Multi-license terms apply (see [`LICENSE`](LICENSE)):

- **Manuscripts & Figures (`publication/`):** [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/)
- **Source Code (`core/`, `simulacion/`, `engine/`, `tests/`, `audit/`, `cad_blender/`):** [MIT License](https://opensource.org/licenses/MIT)
- **Reproducible Numerical Datasets (`*.json`, `*.csv`):** [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/)

*Note: Third-party copyrighted PDFs are strictly excluded from this repository; all 34 scholarly references are cited exclusively via verified CrossRef DOIs and all 9 IPC prior-art references via public patent records.*
