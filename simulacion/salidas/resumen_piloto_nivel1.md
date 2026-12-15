# Resumen Cuantitativo — Piloto Rápido Nivel 1 (T-020-piloto, v2 verificada)

> **Nota de trazabilidad (actualizada en Bloque 0 / T-030):** Este archivo conserva la salida original del piloto fail-fast v2 (`piloto_nivel1.py`) previo a la auditoría adversarial. Para los veredictos definitivos congelados —en particular la reclasificación de **H3** a **`PARCIALMENTE CONFIRMADA`** (*splitting* puro `9,6–12,3% < 15%`, doble banda `+149,3%` geométrica), la exclusión de `O-1`/`O-2` de H1 en cavidad libre y el MC mecánico+eléctrico unificado (`+39,42 dB` Ctrl-I)— consúltese [`auditoria_piloto.md`](auditoria_piloto.md), [`comparativa_configA_vs_B.md`](comparativa_configA_vs_B.md) y `publication/summary_metrics.json`.

- **Frecuencia nominal:** `100 kHz` | **Corriente nominal ext:** `1.00 A RMS` | **Potencia AC objetivo (`sum I_rms^2 R_AC`):** `0.6697 W`
- **Modelo `R_AC(f)`:** efecto piel exacto Bessel/Kelvin + proximidad aditiva Ferreira (1994) con holguras SSOT reales (`ext: 1.76 mm`, `O-1: 10.58 mm`, `O-2: 1.39 mm`).
- **Cavidad:** `r < 0.7 r_cav = 35 mm` con exclusión estricta de conductor `d_hilo >= 3.0 mm` | **Campo lejano:** `5R = 0.50 m`, `10R = 1.00 m` (esfera Fibonacci 60 pts).

## H1 — Gradiente y Enfoque en Cavidad vs 3 Bobinas XYZ (igual $I^2 R_{\text{AC}}$)

| Configuración | `|grad B|_pico / sqrt(P)` [mT/m/√W] | Contraste foco/fondo | `B_cav` medio [µT] | Aire libre cavidad | `R_AC` media [mΩ] | `P` [W] |
|---|---:|---:|---:|---:|---:|---:|
| `O-0_hueco_oscuro` | 5.995 | 160.42× | 59.39 | 100% | 83.72 | 0.6697 |
| `O-0_hueco_enfase` | 7.797 | 7.46× | 23.45 | 100% | 83.72 | 0.6697 |
| `O-1_octo` | 689.769 | 273.95× | 209.70 | 91% | 84.80 | 0.6697 |
| `O-2_subtets` | 167.358 | 303.62× | 95.40 | 76% | 56.42 | 0.6697 |
| `XYZ_baseline` | 4.455 | 53.37× | 199.77 | 100% | 258.11 | 0.6697 |

**Veredicto H1 (`O-0_hueco_oscuro` vs `XYZ_baseline`, 100% cavidad libre): `CONFIRMADA`** (ganancia gradiente `+34.6%`, contraste foco/fondo `+200.6%`; umbral prerregistrado: `>= +25%`).

## H2 — Confinamiento en Modo Oscuro (`4 UP + 4 DOWN`) vs En-Fase Dipolar

- Momento dipolar residual: `|m_dark| = 1.049e-04 A·m²` vs en-fase `|m_inphase| = 0.1819 A·m²` (supresión dipolar `99.94%`).
- Ley de decaimiento campo lejano (5R→10R): **`r^-5.57`** (dipolo ideal `r^-3.00`).
- Retención de campo interno útil (`r=25 mm`): **`294.9%`** del caso en-fase (umbral `>= 30%`).
- Factor de calidad nominal de bobinas externas: `Q_ext = 41.2`.

| Radio | Atenuación Ideal [dB] | MC ±2% Control-I `p05 / med / p95` [dB] | MC ±2% Tensión lazo abierto `p05 / med / p95` [dB] |
|---|---:|---:|---:|
| `5R` | **+42.25** | **+39.81** / +41.74 / +42.30 | +12.00 / +17.54 / +25.26 |
| `10R` | **+57.73** | **+42.35** / +50.76 / +57.53 | +12.03 / +17.75 / +27.94 |

**Veredicto H2: `CONFIRMADA`** (Ideal 5R `+42.25 dB >= 20 dB`, MC Control-I p05 `+39.81 dB >= 12 dB`, retención interna `294.9% >= 30%`). *Nota de ingeniería:* con `Q_ext = 41.2`, la excitación en tensión en lazo abierto sin regulación de corriente degrada el p05 a `+12.00 dB` por desintonía de fase; se requiere control de corriente por canal (como OctoMag).

## H3 — Inducción AC Activa/Pasiva y Doble Banda Fractal (`ext` $a$ ↔ `O-2` $a/2$)

- Par de máximo acoplamiento: **`N1_DN4 ↔ N1_O2_UP4`**, **`k_ext-int = 0.0959`** (umbral `>= 0.05`).
- Contraste de aislamiento intra-capa: `k_ext-ext max = 0.0098`, `k_o2-o2 max = 0.0083` (`k_ext-int` es **`9.8×`** mayor que el acoplo lateral!).
- **Régimen A (Doble Banda Fractal, `C` uniforme):** picos en `[99.6, 248.9] kHz` → **`Δf/f0 = 149.3%`** (MC ±2% p05: `145.3%`), eficiencia WPT real máx `64.25%`.
- **Régimen B (Co-Resonante 100 kHz, `R_load = 0.25 Ω`):** 16 modos normales en `[94.13, 106.47] kHz` (`spread = 12.3%`), eficiencia WPT real máx **`40.34%`**.
- **Régimen temporal:** correlación envolvente ring-down bajo MC ±2% en `L, C`: mediana **`0.998`** (p05 `0.993`); balance integral de energía ODE: **`5.80e-06`**.

**Veredicto H3: `CONFIRMADA`** (`k_ext-int = 0.0959 >= 0.05`, doble banda fractal `Δf/f0 = 149.3% >= 15%`, estabilidad envolvente ring-down MC mediana `0.998`).
