# Estudio de Factibilidad Acotado — Nivel 2 (`64` Pirámides + `14` Octaedros IVM)

- **Alcance declarado:** estudio de **factibilidad geométrica y electromagnética** (validación sin colisiones, momento dipolar neto, decaimiento en `5R₂ / 10R₂` y `k_ij` en 6 pares representativos). El cómputo completo de la matriz $\mathbf{M}_{78\times 78}$ y la banda de dispersión MI 3D queda explícitamente reservado como **trabajo futuro**.

## 1. Validación Geométrica SSOT (`core/geometry_core.py`)
- **Módulos:** `64` bobinas piramidales (`32 UP +Z [CCW]` + `32 DOWN -Z [CW]`) + `14` octaedros internos (`8` centros de estrella + `6` puentes axiales).
- **Holguras mínimas verificadas:** `1,63 mm` entre pirámides y `7,26 mm` en octaedros (**cero colisiones**, `test_geometry_core.py` 100% PASS).
- **Cobre total (64 pirámides):** `55.4 m` (`0.60 kg`), envolvente radial máxima `137.7 mm` (`R₂ = 2a = 200 mm`).
- **Resistencia AC a `100 kHz`:** `29.54 mΩ` por bobina (`P = 1.891 W` a `1 A RMS`).

## 2. Momento Dipolar Neto y Campo Lejano en Modo Oscuro (`5R₂ = 1,0 m`, `10R₂ = 2,0 m`)
- **Aclaración metodológica obligatoria:** las atenuaciones siguientes son una **comprobación de factibilidad frente al propio modo en-fase de Nivel 2**, y **NO un resultado comparativo frente a líneas base externas** (`XYZ`, `AH-6`).
- **Momento dipolar residual:** `|m_dark| = 1.979e-04 A·m²` frente a en-fase `|m_inphase| = 0.2642 A·m²` (supresión dipolar **`99.93%`**).
- **Atenuación a `5R₂` (`1,0 m`):** **`+59.30 dB`** (`B_dark = 0.040 nT` vs `B_inphase = 36.46 nT`).
- **Atenuación a `10R₂` (`2,0 m`):** **`+61.85 dB`** (`B_dark = 0.0037 nT` vs `B_inphase = 4.56 nT`).
- **Pendiente de decaimiento `5R₂ → 10R₂`:** **`r^-3.42`**, explicada físicamente porque a `1,0–2,0 m` (`7,3–14,5 × r_max`) los multipolos superiores ($l \ge 4$) ya han decaído y emerge el **dipolo residual de la hélice discreta** (`|m_dark| = 1,98×10⁻⁴ A·m²`).

## 3. Coeficientes de Acoplamiento `k_ij` en 6 Pares Representativos

| Relación geométrica en Nivel 2 | Par SSOT | Dist. centros [mm] | `M_ij` [nH] | `|k_ij|` |
|---|---|---:|---:|---:|
| Intra-estrella adyacente (UP <-> DOWN) | `N2_S0_UP1` ↔ `N2_S0_DN2` | 50.5 | +2.5 | **0.00241** |
| Intra-estrella misma subred (UP <-> UP) | `N2_S0_UP1` ↔ `N2_S0_UP2` | 60.0 | +8.2 | **0.00774** |
| Inter-estrella adyacente (vecino más cercano) | `N2_S0_UP1` ↔ `N2_S1_DN1` | 36.4 | -2.4 | **0.00224** |
| Inter-estrella antípoda (extremo opuesto) | `N2_S0_UP1` ↔ `N2_S7_UP1` | 147.0 | +1.1 | **0.00102** |
| Pirámide <-> Octaedro centro de su estrella | `N2_S0_UP1` ↔ `N2_OCT_S0` | 43.0 | +103.0 | **0.07197** |
| Pirámide <-> Octaedro puente axial más cercano | `N2_S0_UP1` ↔ `N2_OCT_BR_NY` | 34.9 | -32.2 | **0.02247** |

## 4. Conclusión de Factibilidad Nivel 2
- El teselado IVM de 64 bobinas escala sin colisiones (`1,63 mm` holgura) y conserva la supresión multipolar en Modo Oscuro en `5R₂ / 10R₂`.
- El acoplamiento mutuo es fuertemente local (máximo hacia el octaedro central de cada estrella `|k| = 0,0720` y puente axial `0,0225`, cayendo a `0,00102` en pares antípodas — `70×` menor), confirmando la viabilidad de modelado ralo (*sparse*) en trabajo futuro.
