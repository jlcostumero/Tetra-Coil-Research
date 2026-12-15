# Comparativa Nivel 1: Config. A (Coaxial XY) vs Config. B (Radial Isotrópica) — Bloque 1

- **Fecha:** 2026-12-15 | **Frecuencia:** `100 kHz` | **Potencia AC normalizada:** `0.6697 W`
- **Geometría SSOT:** mismos 8 tetraedros regulares (`a = 100 mm`, `18 espiras`, `r_w = 0,95 mm`). Holgura mínima verificada en Config. B (Radial): **`10.03 mm`** (cero colisiones; Config. A: `1,76 mm`).
- **Aclaración explícita de recursos:** se reportan en todas las tablas el número de canales activos y la masa de cobre (`Config. A/B`: `8 ch, 538 g`; `AH-6`: `6 ch, 522,2 g`; `XYZ eq. masa`: `3 ch, 522,9 g`; `AH-2`: `2 ch, 174,1 g`).

---

## 1. H1 — Gradiente y Enfoque en Cavidad Libre (`r < 35 mm`, `d_hilo >= 3 mm`, igual `I² R_AC`)

| Configuración | Descripción | Canales | Masa Cu [g] | `R_AC` media [mΩ] | `|∇|B||_pico / √P` [mT/m/√W] | Contraste foco/fondo | `B_cav/√P` [µT/√W] | `CV` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Config_A_Oscuro` | Coaxial XY (4 UP + 4 DN) | 8 | 537.9 | 83.72 | **5.995** | **160.42×** | 72.57 | 0.34 |
| `Config_A_EnFase` | Coaxial XY dipolar (+Z) | 8 | 537.9 | 83.72 | **7.797** | **7.46×** | 28.65 | 0.55 |
| `Config_B_Hedgehog` | Radial 8 afuera (Polywell) | 8 | 538.0 | 82.43 | **6.259** | **49.22×** | 17.74 | 0.65 |
| `Config_B_Alterno` | Radial 4 fuera + 4 dentro | 8 | 538.0 | 82.43 | **8.615** | **53.80×** | 59.54 | 0.53 |
| `Config_B_DipolarZ` | Radial dipolar (+Z) | 8 | 538.0 | 82.43 | **7.150** | **43.97×** | 92.81 | 0.18 |
| `XYZ_igual_masa` | Triaxial circular r=60 mm | 3 | 522.9 | 213.28 | **3.766** | **47.51×** | 359.10 | 0.06 |
| `AH6_activo_m0` | Anti-Helmholtz 6 bobinas | 6 | 522.2 | 106.49 | **5.326** | **16.38×** | 96.31 | 0.34 |
| `AH2_Z_m0` | Par Anti-Helmholtz Z | 2 | 174.1 | 106.49 | **4.344** | **16.44×** | 78.78 | 0.34 |

---

## 2. H2 — Confinamiento en Modo Oscuro (`5R` / `10R`, decaimiento y MC mecánico ±0,2 mm / ±0,5° + ±2% `I, L, C`)

| Modo Oscuro (`8` ch, `538 g`) | `B(5R)` [nT] | `B(10R)` [nT] | Caída `5R→10R` | Aten. `5R` vs dipolar propio | **Aten. `5R` vs `AH-6_activo` (`6ch,522g`)** | **Aten. `10R` vs `AH-6_activo`** | **MC Ctrl-I `5R` (`p05/med/p95`)** | MC V-abierto `5R` (`p05`) |
|---|---:|---:|:---:|---:|---:|---:|---:|---:|
| `Config_A_Oscuro` | 1.551 | 0.0326 | `r^-5.57` | **+42.25 dB** | **+38.00 dB** | **+47.46 dB** | **+39.42** / +41.26 / +42.02 | +12.27 dB |
| `Config_B_Hedgehog` | 1.200 | 0.0251 | `r^-5.58` | **+38.55 dB** | **+40.22 dB** | **+49.74 dB** | **+34.93** / +36.81 / +37.95 | +5.85 dB |
| `Config_B_Alterno` | 9.335 | 0.2918 | `r^-5.00` | **+20.73 dB** | **+22.41 dB** | **+28.43 dB** | **+20.61** / +20.70 / +20.77 | +4.86 dB |

---

## 3. H3 — Acoplamiento AC hacia el Núcleo Fractal O-2 (`a/2` SSOT Coaxial XY)

| Métrica H3 (hacia O-2 SSOT) | **Config. A (Coaxial XY)** | **Config. B (Radial)** | Diferencia A vs B |
|---|---:|---:|---|
| Par de máximo acoplo | `N1_DN4 <-> N1_O2_UP4` | `N1_RAD_8_B <-> N1_O2_UP4` | — |
| **`k_ext-int` máximo** | **0.0959** | **0.0966** | `-0.7%` |
| `k_ext-ext` intra-capa máx. | 0.0098 | 0.0399 | — |
| **Aislamiento `k_ei / k_ee`** | **9.8×** | **2.4×** | `+306.4%` |
| *Mode splitting* co-resonante (16 modos) | 12.3% | 15.8% | Config. A `< 15%` (H3 parc. conf.); B `15,8%` por mayor `k_ee` |
| Doble banda geométrica (`C` uniforme) | 149.1% | 149.1% | Origen geométrico $a$ vs $a/2$ |
| Eficiencia WPT `η_max` (`R_load = 0,10 Ω`) | **47.21%** | **50.31%** | `-3.09 pp` |
| Eficiencia WPT `η_max` (`R_load = 0,25 Ω`) | **40.34%** | **44.15%** | `-3.81 pp` |

---

## 4. Síntesis Técnica: ¿Qué gana y qué pierde Config. A frente a Config. B?
- **Config. A (Coaxial XY):** todas las espiras son coplanares horizontales (fabricación por planos paralelos / soporte único) y ofrece acoplo selectivo superior hacia el núcleo coaxial O-2 (`k = 0.0959`, aislamiento `9.8×`).
- **Config. B (Radial 8 diagonales):** ofrece simetría cúbica isotrópica en sus 8 ejes (útil para dirección omnidireccional 3D y cúspide tipo Polywell en modo `Hedgehog`), pero complica la fabricación (8 planos de devanado distintos a `70,53°`) y su desempeño exacto frente a Config. A en H1, H2 y H3 queda reflejado sin retocar en las tablas anteriores.
