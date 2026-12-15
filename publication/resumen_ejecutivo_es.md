# Resumen Ejecutivo — Documento 1 (`TC-2026-01`, Draft v1.4 Camera-Ready)

- **Título propuesto (EN):** *Self-Shielded Stella Octangula Coil Array: Far-Field Suppression with an Open Working Cavity and Current-Control Requirements*
- **Título equivalente (ES):** *Arreglo de bobinas Stella Octangula autoapantallado: supresión de campo lejano con cavidad de trabajo abierta y requisitos de control de corriente*
- **Autor:** José Luis Costumero Burgos (Investigador Aplicado Independiente, Madrid — ORCID: 0009-0009-6913-6954)
- **Nivel de madurez tecnológica:** TRL 2–3 (estudio teórico/numérico prerregistrado y verificado de forma independiente; prototipo físico y ensayo en banco reservados al Documento 2).
- **Manuscrito compilado:** `publication/paper_tetra_coil.pdf` (`publication/paper_tetra_coil.tex`, 100% macros SSOT de `publication/metrics_macros.tex`, 43 citas verificadas).

---

## 1. Hallazgos Principales y Posicionamiento Honesto

1. **Qué hace única a Config. A (Coaxial XY, 8 canales, `537,9 g` Cu, `18` espiras/pirámide, `100 kHz`, `P = 0,6697 W`):**
   - Combina **campo útil en cavidad libre** (`72,6 µT/√W`, retención interna `253,3%` frente a su modo en-fase), **máximo contraste espacial foco/fondo** (`160,4×`, superando al resto de topologías en `≥ 2,98×` y `3,3×` frente a Config. B Hedgehog), **aislamiento inter-canal superior** (`9,8×` frente a `2,4×` en Config. B, reduciendo el acoplo MIMO $k_{\text{ext--ext}} Q$ de `1,64` a `0,40`), y **autoapantallamiento hexadecapolar intrínseco sin envolvente externa** (`+42,25 dB` ideal a `5R`, caída $r^{-5.57}$, `+38,00 dB` ideal / `+35,04 dB` MC $N=1000$ frente a un gradiómetro activo `AH-6`).
2. **Dónde ganan otras topologías (reconocido explícitamente en el paper):**
   - **XYZ triaxial (3 ch.):** claramente superior en **campo central uniforme** (`359,1` vs. `72,6 µT/√W`, `CV = 0,06` vs. `0,34`).
   - **Config. B Hedgehog (8 ch. radiales):** logra menor campo lejano absoluto a `5R` tanto ideal (`1,200` vs. `1,551 nT`) como bajo Monte Carlo $N=1000$ (`1,911` vs. `2,180 nT`, `1,15 dB` más silenciosa en denominador común) y a `10R` (`0,0251` vs. `0,0326 nT`), además de mayor separación hilo-hilo (`10,03` vs. `8,12 mm`), pero **colapsa su campo interior al `19,1%`**, fallando el umbral prerregistrado de refutación (`< 20%`).
   - **Config. B Alterno (8 ch. radiales):** logra el mayor gradiente pico en cavidad (`8,615` vs. `5,995 mT/m/√W`), con menor atenuación en campo lejano (`+22,41 dB` vs. AH-6).
   - **AH-6 Activo (6 ch.):** ofrece `+32,7%` más campo medio en cavidad (`96,3 µT/√W`) a costa de un decaimiento meramente cuadrupolar ($r^{-4}$).

---

## 2. Dos Requisitos de Ingeniería Obligatorios Demostrados

1. **Retorno eléctrico coaxial central obligatorio:** Cada pirámide monocapa debe cerrar su retorno coaxialmente por su eje central. Un retorno recto por arista exterior crea un dipolo transversal de $6,06\times 10^{-3}\,\text{A}\cdot\text{m}^2$ que colapsa la atenuación ideal en `5R` de **`42,25 dB` a `29,33 dB`** ($r^{-3.04}$).
2. **Control en lazo cerrado de corriente y fase por canal:** Con $Q_{\text{ext}} = 41,2$, la excitación en tensión en lazo abierto **falla definitivamente H2** (`p05 = +11,23 dB`, IC 95% `[11,01, 11,56] < 12 dB`, $N=1000$). Sin embargo, el barrido explícito de *jitter* de fase a `100 kHz` demuestra que especificaciones alcanzables en hardware estándar (FPGA/DDS o MCU PWM) preservan un apantallamiento excelente: `±0,5°` (`±13,9 ns`) solo cuesta `0,15 dB`, `±1,0°` (`±27,8 ns`) mantiene `+38,2 dB` (`+34,0 dB` vs. AH-6), `±2,0°` mantiene `+35,8 dB`, y hasta `±5,0°` mantiene `+28,8 dB`.

---

## 3. Veredictos Finales Prerregistrados y Limitaciones

| Hipótesis | Veredicto | Evidencia resumida |
|---|---|---|
| **H1** Gradiente y enfoque vs. XYZ | **CONFIRMADA** *(con matices)* | `+59,2%` gradiente y `+237,6%` foco/fondo frente a XYZ igual masa (O-1/O-2 excluidas por proximidad; XYZ gana en uniformidad). |
| **H2** Modo Oscuro y robustez MC | **CONFIRMADA** *(requiere ctrl-$I$/$\phi$ + retorno coaxial)* | `+42,25 dB` ideal (`5R`), retención `253,3%`, `B_{5R,p95} = 2,180 nT` (`+35,04 dB` vs. AH-6, $N=1000$). Lazo abierto en tensión **falla** (`+11,23 dB`). |
| **H3** Inducción AC y doble banda O-2 | **PARCIALMENTE CONFIRMADA** | $k_{\text{ext--int}} = 0,0959$, aislamiento `9,8×`, $\eta_{\text{co}} = 47,2\%$ (`0,10 Ω`) / `40,3%` (`0,25 Ω`), batido estable (`p05 = 0,993`). *Splitting* co-resonante puro (`9,6–12,3%`) `< 15%`; doble banda `+149,3%` es geométrica ($a$ vs. $a/2$). |
| **Nivel 2** (`64+14` escalado, $a_2=60\,\text{mm}$) | **Factibilidad interna** *(no comparativa)* | Cero colisiones (`1,63 / 7,26 mm`), `+59,30 / +61,85 dB` frente a su propio en-fase (sin MC); caída $r^{-3.42}$ por dipolo residual de hélice discreta ($1,98\times 10^{-4}\,\text{A}\cdot\text{m}^2$). |

**Sección dedicada de limitaciones (Sección 6 del paper):** modelo de filamentos 1D con aproximación superficial `Y = 0` (`-1,97%` interno / `-2,21%` total en $k$ frente a Kelvin `100 kHz`) y corrientes de Foucault volumétricas en hilo sólido ($r_w/\delta = 4,61$); ausencia de $C_p$ distribuida; márgenes celda-hilo ajustados (`1,39–1,76 mm`; brecha hilo-hilo `8,12 mm` con `0/1000` colisiones en MC); planta MIMO acoplada ($kQ = 0,40$) + escalado térmico (`~190 W` a `1 mT`, `~19 kW` a `10 mT` en aire); ausencia de baseline activamente apantallada; y falta de validación experimental en banco (Documento 2).

---

## 4. Auditoría Adversarial (4 Rondas con Subagentes de Contexto Limpio)
- **Ronda 1 (`audit/ronda1_abogado_diablo.md`):** Física, rigor matemático y cero números escritos a mano → 9 críticos + 5 menores cerrados.
- **Ronda 2 (`audit/ronda2_abogado_diablo.md`):** Metodología, baselines justos y estadística MC → retracción de sesgo de denominador + `N = 1000` unificado con IC 95% + barrido de fase `0,1°–5,0°`.
- **Ronda 3 (`audit/ronda3_abogado_diablo.md`):** 43 citas, arte previo IPC y coherencia de figuras → `references.bib` saneado + 6 figuras regeneradas en inglés limpio.
- **Ronda 4 (`audit/ronda4_abogado_diablo.md`):** Gate final *camera-ready* → **`APROBADO CON CAMBIOS MENORES`** (0 bloqueantes; los 6 pulidos finales aplicados en Draft v1.4).
