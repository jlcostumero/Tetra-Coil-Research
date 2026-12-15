# Auditoría Adversarial del Piloto Nivel 1 — Bloque 0 (`T-020-piloto`)

- **Fecha:** 2026-12-15 | **Frecuencia nominal:** `100 kHz` | **Potencia AC normalizada:** `0.6697 W`
- **Script reproducible:** `simulacion/auditoria_piloto.py` | **Datos:** `simulacion/salidas/auditoria_piloto.json` | **Figura:** `simulacion/salidas/auditoria_bloque0_resumen.png`

---

## 1. Auditoría de la Línea Base XYZ (Masa/Volumen de Cobre y Origen de `R_AC`)

### ¿Por qué `R_AC` de XYZ piloto (`258,1 mΩ`) era `3,1×` la de Config. A (`83,7 mΩ`)?
Por dos factores geométricos objetivos del diseño de la línea base original:
1. **Longitud por bobina:** cada bobina circular XYZ (`12 espiras × 2π × 60 mm`) mide **`4,58 m`** de hilo, frente a **`2,60 m`** por pirámide de Config. A (`1,76×` más `R_DC` por bobina).
2. **Proximidad por paso apretado:** XYZ piloto tenía paso `2,4 r_w = 2,28 mm` (`η_p = 0,833`), frente a `3,69 mm` (`η_p = 0,515`) en Config. A. Como el factor de proximidad de Ferreira escala con `η_p²`, XYZ sufrió `2,6×` más pérdidas de proximidad por metro (`F_tot = 9,53` vs `5,34`).
3. Además, XYZ piloto solo usaba **`346,6 g`** de cobre (3 bobinas, `13,64 m`) frente a **`537,9 g`** en Config. A (8 bobinas, `21,18 m` incluyendo retorno coaxial; `529 g` solo hélice).

### Repetición de H1 con líneas base XYZ justas (igual masa de cobre y/o volumen, `r < 35 mm`, `d_hilo >= 3 mm`)

| Configuración | Bobinas | Long. total [m] | Masa Cu [g] | Paso [mm] | `R_AC` media [mΩ] | `|∇|B||_pico / √P` [mT/m/√W] | Contraste foco/fondo | `B_cav/√P` [µT/√W] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Config_A_O0_oscuro` | 8 | 21.18 | 537.9 | 3.69 | 83.72 | **5.995** | **160.42×** | 72.57 |
| `Config_A_O0_enfase` | 8 | 21.18 | 537.9 | 3.69 | 83.72 | **7.797** | **7.46×** | 28.65 |
| `XYZ_piloto_orig` | 3 | 13.64 | 346.6 | 2.28 | 258.11 | **4.455** | **53.37×** | 244.11 |
| `XYZ_igual_masa_r60` | 3 | 20.58 | 522.9 | 3.69 | 213.28 | **3.766** | **47.51×** | 359.10 |
| `XYZ_igual_masa_vol_r85` | 3 | 20.97 | 532.6 | 3.69 | 217.23 | **1.454** | **18.33×** | 199.08 |
| `XYZ_igual_masa_hilo_grueso` | 3 | 13.71 | 540.7 | 3.69 | 147.22 | **4.303** | **51.19×** | 310.12 |

**Hallazgo Punto 1 (datos exactos):**
- **La ventaja de Config. A sobre XYZ NO desaparece al igualar masa de cobre ni paso de espira — de hecho aumenta:** frente a `XYZ_igual_masa_r60` (`522,9 g`, paso `3,69 mm`, `18 espiras`), `O-0_hueco_oscuro` (`5.995`) supera a XYZ (`3.766`) en **`+59.2%`** en gradiente y **`+237.6%`** en contraste foco/fondo (`160.4×` vs `47.5×`). Repartir 18 espiras con paso `3,69 mm` alarga el solenoide XYZ (`66 mm`), haciendo su campo interior más uniforme (`359 µT/√W`) pero reduciendo su gradiente.
- Frente a `XYZ_igual_masa_hilo_grueso` (`540,7 g`, hilo `r_w = 1,18 mm`, `12 espiras`, `R_AC = 147,2 mΩ`), Config. A sigue ganando **`+39.3%`** en gradiente (`5.995` vs `4.303`) y **`+213.4%`** en contraste foco/fondo.
- Frente a `XYZ_igual_masa_vol_r85` (`532,6 g`, misma envolvente `r = 85 mm`), la ganancia sube a **`+312.3%`** en gradiente y **`+775.0%`** en foco/fondo.
- **Contrapartida honesta:** XYZ triaxial sigue siendo claramente superior si el objetivo es **campo uniforme máximo** en la cavidad (`244–359 µT/√W` frente a `72,6 µT/√W` en Config. A Modo Oscuro).

---

## 2. Anomalías de O-1 (`689`) y O-2 (`167 mT/m/√W`) — Efecto de Proximidad al Conductor

**Diagnóstico confirmado:** los valores extremos de `O-1` (`689,8`) y `O-2` (`167,4 mT/m/√W`) **NO son una ventaja mágica de cavidad libre**, sino el campo $1/r$ próximo al conductor porque `O-1` invade el borde de la esfera (`r_wire = 29,8 mm` vs `r_eval = 35 mm`) y `O-2` ocupa gran parte del volumen interior (`r_wire = 8,2..44,2 mm`). Al aumentar la distancia mínima de exclusión `d_min`, el gradiente se desploma:

| Configuración | `d_min = 3 mm` (`% aire`) | `d_min = 5 mm` (`% aire`) | `d_min = 10 mm` (`% aire`) | `d_min = 15 mm` (`% aire`) | Cavidad central limpia |
|---|---|---|---|---|---|
| `O-0_hueco_oscuro` | 5.99 (100%) | 5.82 (100%) | 5.82 (99%) | 5.74 (85%) | 100% libre en r≤35mm |
| `O-1_octo` | 689.77 (91%) | 24.11 (75%) | 10.42 (47%) | 10.18 (24%) | r≤20mm: 9.48 (100%) |
| `O-2_subtets` | 167.36 (76%) | 26.96 (53%) | 9.04 (19%) | 6.75 (4%) | r≤6mm: 16.20 (100%) |

- **Regla para el paper:** `O-1` y `O-2` **NO deben compararse** en gradiente contra `O-0` o `XYZ` dentro de `r < 35 mm` porque contienen bobinados dentro de ese volumen. En la esfera realmente libre interior de `O-1` (`r <= 20 mm`, `100%` aire), el gradiente es **`9.48 mT/m/√W`** (del mismo orden de magnitud físico, no `689`!).

---

## 3. Línea Base con Momento Dipolar Neto Cero: Gradiómetro Anti-Helmholtz de 6 Bobinas (`AH-6`) y Par `AH-2`

Se evaluaron **tres** configuraciones anti-Helmholtz de momento dipolar neto exactamente nulo (`|m_tot| < 10⁻¹⁷ A·m²`, paso `3,69 mm`; **aclaración explícita:** `AH-6` emplea **6 canales y `522,2 g` de cobre** frente a **8 canales y `537,9 g` de cobre (`+3,0%`)** en Config. A con retorno coaxial, mientras `AH-2` emplea **2 canales y `174,1 g`**):
1. **`AH-6_activo` (`I = [+2, +2, -1, -1, -1, -1]` en pares Z, X, Y):** gradiómetro triaxial activo de 6 bobinas con gradiente cuadrupolar real en cavidad (`|∇|B||_pico/√P = 5.326 mT/m/√W`, `B_cav/√P = 96.31 µT/√W`, contraste `16.38×`).
2. **`AH-6_iso` (`I = [+1, +1, +1, +1, +1, +1]`):** caso degenerado donde la suma de los tres tensores cuadrupolares ortogonales es idénticamente nula (`diag(1,-½,-½) + diag(-½,1,-½) + diag(-½,-½,1) = 0`), anulando el campo **también dentro de la cavidad** (`|∇|B||_pico/√P = 0.553 mT/m/√W`, `B_cav/√P = 2.11 µT/√W` — **`34×` más débil** que Config. A).
3. **`AH-2` (par anti-Helmholtz clásico en Z, 2 bobinas):** `|∇|B||_pico/√P = 4.344 mT/m/√W`, contraste `16.44×`.

### Comparación en H1 y H2 frente a las líneas base `m = 0` (igual `I² R_AC`)
- **En H1 (gradiente en `r < 35 mm`):** Config. A `O-0_oscuro` (`5.995`) frente a `AH-6_activo` (`5.326`): **`+12.6%`**; frente a `AH-2` (`4.344`): **`+38.0%`**.

| Radio | `B_dark` Config. A [nT] | `B` En-Fase [nT] | `B` XYZ-3 [nT] | `B` `AH-6_activo` (`m=0`) [nT] | `B` `AH-2` (`m=0`) [nT] | `B` `AH-6_iso` (cav. nula) [nT] | **Aten. vs `AH-6_activo`** | **Aten. vs `AH-2`** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `5R` | **1.551** | 200.81 | 397.21 | 123.14 | 100.52 | 0.378 | **+38.00 dB** | **+36.24 dB** |
| `10R` | **0.033** | 25.10 | 49.69 | 7.70 | 6.28 | 0.006 | **+47.46 dB** | **+45.70 dB** |

**Hallazgo sobresaliente Punto 3:** frente a cualquier gradiómetro anti-Helmholtz **operativo** con momento dipolar neto cero (`AH-6_activo` y `AH-2`), Config. A Modo Oscuro atenúa el campo lejano en **`+38.00 dB` / `+36.24 dB` a `5R`** y **`+47.46 dB` / `+45.70 dB` a `10R`**. ¿Por qué? Porque los anti-Helmholtz operativos cancelan el dipolo ($l=1$, $r^{-3}$) pero conservan un **cuadrupolo ($l=2$, $r^{-4}$) fuerte**, mientras que Config. A cancela **dipolo + cuadrupolo + octupolo** (caída hexadecapolar $r^{-6}$) **sin anular el campo útil en la cavidad** (a diferencia de `AH-6_iso`, que al cancelar el cuadrupolo colapsa `B_cav` en `34×`).

---

## 4. Explicación Física de la Métrica de Cavidad (`59 µT` en Oscuro vs `23 µT` en En-Fase)

La etiqueta *«retención 294,9%»* resulta contraintuitiva sin contexto y se sustituye en el paper por `B_cav / √P` y el coeficiente de variación `CV = σ/|B|`:

- **`O-0_hueco_enfase` (all `+Z`):** las 2 bobinas polares (`z = ±73 mm`) generan **`+33.71 µT`** en el origen, pero las 6 bobinas ecuatoriales situadas a los lados (`z = ±8,2 mm`, `r_xy ≈ 55 mm`) inyectan flujo de retorno en sentido opuesto **`-34.11 µT`** → **cancelación mutua en el centro** (`|B(0)| = 1.08 µT`, media en `r=25 mm`: `19.24 µT` = **`23.51 µT/√W`**, `CV = 0.26`).
- **`O-0_hueco_oscuro` (`4 UP + 4 DOWN`):** las 3 bobinas ecuatoriales superiores (`m_z < 0`) y las 3 inferiores (`m_z > 0`) forman una cúspide anti-Helmholtz (nulo en `(0,0,0)`: `|B(0)| = 0.58 µT`), pero sus campos se **refuerzan lateralmente** en todo el volumen de la cavidad (`r = 25 mm`: `56.75 µT` = **`69.34 µT/√W`**, `CV = 0.22`).
- Por tanto, la arquitectura no tiene un campo uniforme en el centro en Modo Oscuro (tiene un nulo central de cúspide con `CV = 0,34` en `r < 35 mm`), pero sí un campo medio en cavidad `2,5–2,9×` superior al modo en-fase.

---

## 5. Ajuste Multipolar (`l = 1..4`) de la Pendiente `r⁻⁵·⁵⁷` y Ruido Numérico a `10R`

- **Verificación de ruido numérico a `10R`:** una sola bobina produce `3.15 nT` a `10R` (suelo de precisión máquina `~10⁻¹⁴`: `3.15e-14 nT`), mientras `B_dark(10R)` vale **`0.0326 nT`** → **`SNR numérico = 1.0e+12`** (**NO es ruido numérico**, está 11 órdenes de magnitud por encima del error de redondeo!).
- **Ajuste multipolar NNLS (`B(r) = Σ c_l (R/r)^(l+2)`, error máx. relativo `7.44%` en `2R..20R`):**
  - En **`5R`:** `l=1 (r⁻³)`: `6.4%`, `l=2 (r⁻⁴)`: `0.0%`, `l=3 (r⁻⁵)`: `0.0%`, `l=4 (r⁻⁶)`: `93.6%`.
  - En **`10R`:** `l=1 (r⁻³)`: `35.3%`, `l=2 (r⁻⁴)`: `0.0%`, `l=3 (r⁻⁵)`: `0.0%`, `l=4 (r⁻⁶)`: `64.7%`.
- **Pendientes log-log locales:** `2R_to_3R`: `r^-5.99`, `3R_to_4R`: `r^-5.98`, `4R_to_5R`: `r^-5.95`, `5R_to_7R`: `r^-5.82`, `7R_to_10R`: `r^-5.33`, `10R_to_15R`: `r^-4.35`, `15R_to_20R`: `r^-3.55`.
- **Explicación física:** entre `3R` y `10R` dominan el **octupolo ($r^{-5}$) y hexadecapolo ($r^{-6}$)** porque la simetría `4 UP + 4 DOWN` cancela tanto el dipolo como el cuadrupolo; a distancias muy lejanas (`15R–20R`), el dipolo residual de discretización helicoidal (`|m_dark| = 1,05×10⁻⁴ A·m²`) empieza a emerger suavizando la pendiente hacia `r⁻³`.

---

## 6. Monte Carlo Completo: Tolerancias Mecánicas (`±0,2 mm`, `±0,5°`) + Eléctricas (`±2%` en `I, L, C`, `N=120`)

| Escenario Monte Carlo | `5R` (`p05 / mediana / p95`) [dB] | `10R` (`p05 / mediana / p95`) [dB] | ¿Supera umbral `≥ 12 dB` (`p05` a `5R`)? |
|---|---:|---:|:---:|
| Solo mecánico (`±0,2 mm`, `±0,5°`) | **+41.23** / +42.01 / +42.22 | **+47.11** / +52.69 / +56.50 | ✅ SÍ |
| **Mecánico + Control-I (`±2%` I, L, C)** | **+39.72** / +41.41 / +42.16 | **+42.30** / +48.36 / +53.90 | ✅ SÍ |
| Mecánico + Tensión lazo abierto (`±2%`) | +11.74 / +17.53 / +23.86 | +11.78 / +17.76 / +25.74 | ❌ NO |

- **Lectura clave:** incluso añadiendo errores realistas de fabricación mecánica (`±0,2 mm` en los 3 ejes y `±0,5°` de inclinación por bobina), el Modo Oscuro con control de corriente mantiene **`p05 = +39.72 dB` a `5R`** y **`+42.30 dB` a `10R`**, muy por encima del umbral prerregistrado de `12 dB`.

---

## 7. Sensibilidad de H1 al Radio de Cavidad (`25, 35, 45 mm`) y `O-0_enfase` vs `O-0_oscuro`

| Radio cavidad | `O-0_oscuro` [mT/m/√W] | `O-0_enfase` [mT/m/√W] | `XYZ_orig` [mT/m/√W] | `XYZ_eq_masa` [mT/m/√W] | `XYZ_eq_vol` [mT/m/√W] | `AH-6_activo` [mT/m/√W] | Ganancia `O-0_osc` vs `XYZ_orig` / `XYZ_eq_masa` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `r ≤ 25 mm` | 4.351 | **3.556** | 2.734 | 2.781 | 1.107 | 5.327 | `+59.2%` / `+56.5%` |
| `r ≤ 35 mm` | 5.995 | **7.797** | 4.455 | 3.766 | 1.454 | 5.326 | `+34.6%` / `+59.2%` |
| `r ≤ 45 mm` | 43.839 | **40.709** | 8.160 | 4.872 | 2.041 | 6.249 | `+437.3%` / `+799.8%` |

- **Resultado de sensibilidad:** la ganancia de `O-0_hueco_oscuro` frente a `XYZ_orig` y `XYZ_eq_masa` **supera el umbral `+25%` en los tres radios** (`25, 35 y 45 mm`). Se reconoce explícitamente que **`O-0_hueco_enfase` rinde mayor gradiente pico en `r = 35 mm`** (`7,80` vs `6,00 mT/m/√W`, a costa de perder el Modo Oscuro y caer su contraste foco/fondo a `7,5×`).

---

## 8. Auditoría Profunda de H3: Doble Banda Geométrica vs *Mode Splitting*, `R_load` y `C_p` Parásita

### Separación de mecanismos físicos (`99,6` vs `248,9 kHz`)
1. **Doble banda geométrica fractal (`C` uniforme):** sin acoplo alguno (`M = 0`), la escala `a` (`L = 5,50 µH`) resuena a **`100.0 kHz`** y la escala `a/2` (`L = 0,89 µH`) a **`249.1 kHz`** (razón geométrica $\sqrt{L_{\text{ext}}/L_{\text{O2}}} = 2.49$ → separación **`+149%`**). El acoplo mutuo (`k = 0.0959`) solo desplaza ligeramente esas dos bandas (`99.2–101.8` y `248.0–252.7 kHz`). **Es decir: el `149%` proviene de la geometría fractal $a$ vs $a/2$, NO de *mode splitting* por acoplo.**
2. ***Mode splitting* puro por acoplo mutuo (régimen co-resonante a `100 kHz`):** un par aislado con `k = 0.0959` desdobla en `[95.52, 105.17] kHz` (**`9.6%`**), y la red completa de 16 bobinas extiende sus modos normales a `[94.13, 106.47] kHz` (**`12.3%`** — real y medible, pero **inferior al `15%`** si se mide solo *splitting* co-resonante).

### Sensibilidad a la carga pasiva `R_load` (`0,10`, `0,25`, `1,00 Ω`)

| `R_load` [Ω] | `Q_O2` cargado | `η_max` co-resonante [%] | `η_max` fractal [%] | `|V_load|_pico` co-res. [V] | Picos resueltos co-res. [kHz] | Splitting resuelto [%] |
|---:|---:|---:|---:|---:|---|---:|
| `0.10` | 4.31 | **47.21%** | 59.38% | 4.79 | `[99.08, 101.92]` | 2.8% |
| `0.25` | 1.99 | **40.34%** | 64.25% | 8.15 | `[99.25]` | 0.0% |
| `1.00` | 0.54 | **22.43%** | 46.88% | 12.68 | `[99.41]` | 0.0% |

### Estimación de capacitancia parásita `C_p` (fórmula de Medhurst × factor conservador 3× por holguras 1,4–1,8 mm)
- `C_p,ext ≈ 15 pF` vs condensador de sintonía `C_tune,ext = 461.1 nF` → **`SRF_ext ≈ 17.5 MHz`** (desvío en frecuencia a 100 kHz: **`0.0016%`**).
- `C_p,O2 ≈ 8 pF` vs `C_tune,O2 = 2860.3 nF` → **`SRF_O2 ≈ 59.8 MHz`** (desvío a 100 kHz: **`0.0001%`**).
- **Conclusión:** a `100 kHz` (y `250 kHz`), la capacitancia parásita entre espiras es 4 órdenes de magnitud menor que `C_tune` (`< 0,002%` de desvío); solo sería crítica si se operara por encima de `5–10 MHz` (limitación documentada honestamente).

---

## 9. Veredicto Adversarial Final tras el Bloque 0

| Hipótesis | Veredicto Piloto v2 | **Veredicto Adversarial Bloque 0** | Justificación honesta y rigurosa |
|---|---|---|---|
| **H1** Gradiente / enfoque en cavidad vs XYZ | CONFIRMADA | **`CONFIRMADA (con matiz O-1/O-2 y modo en-fase)`** | Config. A `O-0_hueco_oscuro` supera a **todas** las líneas base XYZ justas en gradiente (`+34,6%` orig, **`+59.2%`** igual masa, **`+39.3%`** hilo grueso, **`+312.3%`** igual masa+vol) y en contraste foco/fondo (`+200%` a `+775%`), manteniéndose `> +34%` en `r = 25, 35 y 45 mm`. **Matices obligatorios:** `O-1`/`O-2` se excluyen de H1 en cavidad libre (singularidad de proximidad al cobre), `O-0_enfase` rinde más gradiente en `35–45 mm` perdiendo Modo Oscuro, y XYZ sigue ganando en campo uniforme (`B_cav/√P`). |
| **H2** Confinamiento robusto en Modo Oscuro | CONFIRMADA | **`CONFIRMADA (con requisito de control de corriente)`** | **Resultado estrella, totalmente robusto:** atenuación ideal `+42,25 dB` (`5R`) y `+57,73 dB` (`10R`), decaimiento hexadecapolar real (`SNR = 10¹²`), **`+38.00 dB` mejor a `5R` que `AH-6_activo` (`6` canales, `522,2 g` Cu, `m=0`)** y **`+36.24 dB` mejor que `AH-2` (`2` canales, `174,1 g`, `m=0`)** — aclarando que Config. A emplea `8` canales y `537,9 g` de cobre (con retorno coaxial central obligatorio). Sobrevive MC mecánico (`±0,2 mm / ±0,5°`) + eléctrico (`±2%`) con **`p05 = +39.72 dB`** (`N=120`, o **`+39.42 dB`** en `N=100` unificado en `summary_metrics.json`) bajo control de corriente; en **tensión lazo abierto falla/bordeando el umbral** (`p05 = +11.74 dB` en `N=120` y `+12.27 dB` en `N=100`, límite `12 dB`). |
| **H3** Inducción AC y doble banda fractal O-2 | CONFIRMADA | **`PARCIALMENTE CONFIRMADA`** | Acoplamiento real `k_ext-int = 0,0959` (`9,8×` el intra-capa), eficiencia WPT co-resonante de hasta **`47.2%`** (`R_load = 0,10 Ω`) y `C_p` despreciable (`< 0,002%`) a `100 kHz`. **Reclasificación honesta:** el *mode splitting* puro por acoplo mutuo en co-resonancia es **`9,6–12,3%`** (**por debajo del umbral del `15%`**) y solo resuelve dos picos en `V_load` con carga ligera (`R_load = 0,10 Ω`); la separación `Δf/f0 = 149%` proviene de la **doble banda geométrica `a` vs `a/2`** con `C` uniforme, y así se redactará en el Paper 1. |
