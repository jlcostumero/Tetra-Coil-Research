# Informe de Revisión Adversarial Independiente — T-030 (Pre-Redacción)

- **Fecha:** 2026-12-15
- **Auditor independiente:** subagente de contexto limpio `independent_em_auditor` (conversación `7333297e-4be2-4d8f-9cec-62bc7d758041`), sin acceso de escritura ni importación de `simulacion/em_core.py` ni `magpylib`.
- **Veredicto inicial del auditor:** `APROBADO CON OBSERVACIONES` (5 observaciones técnicas/documentales concretas).
- **Estado tras resolución:** **TODAS las 5 observaciones cerradas y verificadas al 100% antes del commit de Bloque 3.**

---

## 1. Recálculo Independiente Desde Cero (Sin `em_core.py` ni `magpylib`)

El auditor implementó un código independiente en NumPy puro directamente sobre las coordenadas 3D de `core/geometry_core.py` utilizando:
- **Ley de Biot-Savart analítica por segmento** (fórmula de Hanson & Hirshman, 2002) sobre esfera Fibonacci (`N = 60` y convergencia a `N = 1000` puntos).
- **Fórmula integral doble de Neumann** mediante cuadratura de Gauss-Legendre (`3` y `5` puntos por segmento) para $M_{ij}$ y auto-inductancia $L$ con límite de corriente superficial de alta frecuencia ($Y = 0$) y contraste con el valor exacto de Bessel/Kelvin a `100 kHz` ($Y_{\text{AC}}$).

### 1.1 Atenuación de Modo Oscuro a `5R` (`0,50 m`) y Sensibilidad al Retorno Coaxial

| Magnitud (`5R = 0,50 m`, Config. A Nivel 1) | Reportado (`em_core.py` / SSOT) | Recálculo independiente (`N = 60`) | Recálculo independiente (`N = 1000`) | Diferencia relativa |
|---|---:|---:|---:|---:|
| $B_{\text{rms}}$ Modo Oscuro (retorno coaxial central) | `1,551 nT` | `1,5521 nT` | — | `+0,072%` |
| $B_{\text{rms}}$ En-Fase (retorno coaxial central) | `200,81 nT` | `200,85 nT` | — | `+0,020%` |
| **Atenuación `Att_5R` (retorno coaxial central)** | **`+42,25 dB`** | **`+42,239 dB`** | **`+42,232 dB`** | **`-0,011 dB` (`-0,026%`)** |
| **Sensibilidad:** retorno recto por arista exterior (`p_end → p_start`) | — | **`+29,33 dB`** (`r^-3.035`) | — | **Degradación `-12,9 dB`** |

**Hallazgo de ingeniería crítico (incorporado a Paper 1):** El retorno eléctrico coaxial por el eje central de cada pirámide NO es un detalle cosmético del modelo de filamentos, sino un **requisito constructivo obligatorio**. Un retorno recto exterior crea un momento dipolar residual transversal de `6,06 × 10⁻³ A·m²` que colapsa la atenuación en `5R` de `42,25 dB` a `29,33 dB` y la pendiente de caída de hexadecapolar (`r^-5.57`) a dipolar (`r^-3.04`).

### 1.2 Coeficiente de Acoplamiento Mutuo `k_ext-int` (`N1_DN4 ↔ N1_O2_UP4`)

| Magnitud (`N1_DN4 ↔ N1_O2_UP4`) | Reportado (`em_core.py` / SSOT) | Recálculo independiente (Gauss-Legendre `Y = 0`) | Contraste AC exacto Kelvin (`100 kHz`, $Y_{\text{AC}}$) | Diferencia |
|---|---:|---:|---:|---:|
| Inductancia mutua $M$ | `-0,212 µH` | **`-0,21204 µH`** | `-0,21204 µH` | `< 0,05%` |
| Auto-inductancia $L_{\text{DN4}}$ | `5,50 µH` | **`5,5096 µH`** | `5,619 µH` (incl. $L_{\text{int}}$) | `+0,17%` |
| Auto-inductancia $L_{\text{O2\_UP4}}$ | `0,89 µH` | **`0,8918 µH`** | `0,910 µH` (incl. $L_{\text{int}}$) | `+0,20%` |
| **Acoplamiento $k_{\text{ext-int}} = |M|/\sqrt{L_1 L_2}$** | **`0,0959`** | **`0,09566`** | **`0,09378`** | **`-0,25%` (`Y=0`) / `-2,21%` (Kelvin)** |

**Conclusión física:** Ambos cálculos principales quedan validados independientemente dentro de `< 0,25%` bajo el mismo modelo de corriente superficial (`Y = 0`), y dentro de `2,21%` frente al límite exacto de inductancia interna de Kelvin a `100 kHz` (diferencia documentada explícitamente en `summary_metrics.json` y en la sección de limitaciones del Paper 1).

---

## 2. Auditoría de Respaldo Bibliográfico y Alcance de Citas (Directrices para `T-199`)

El auditor revisó las afirmaciones del repositorio frente a los 30 DOIs iniciales + 9 patentes y emitió las siguientes reglas de higiene editorial obligatorias para el redactado de `T-199`:

1. **Hipertermia magnética (`dutz2014nano`, `mehdaoui2011afm`, `kumar2011adr`):** requieren amplitudes de `10–30 mT` a `100–300 kHz`. Dado que Config. A en núcleo de aire produce `72,6 µT/√W` en cavidad (`~19 kW` continuos para alcanzar `10 mT` en aire), **NO** debe presentarse como aplicable directamente a hipertermia clínica sin cuantificar explícitamente esa brecha de potencia y la necesidad de núcleos o pulsos.
2. **Sistemas multi-bobina con núcleos ferromagnéticos (`kummer2010octomag`, `sikorski2019bigmag`):** contrastar explícitamente que OctoMag emplea núcleos de hierro blando (alta densidad de flujo pero con histéresis/saturación y pérdidas en AC) frente a nuestra arquitectura de núcleo de aire orientada a AC a `100 kHz`.
3. **Geometrías 2D y mecánica estructural (`baliarda2000tap`, `djuric2017mee`, `lazarus2014tmag`, `ishikawa2016wptc`, `zhao2023ietpel`, `deshpande2001jmps`, `elsayed2010ijss`):** citar estrictamente dentro de su ámbito real (fractales/inductores 2D planares, núcleo toroidal y mecánica estructural de celosías *octet-truss*, respectivamente).
4. **Anclaje Polywell (`santarius1995icops`):** es un resumen de 1 página; sustentar el contexto de Modo Oscuro / Polywell principalmente en `bussard1991fst` y `park2026polywell`.

---

## 3. Matriz de Resolución de las 5 Observaciones del Auditor

| # | Observación detectada por el auditor | Acción correctiva ejecutada | Estado |
|---|---|---|---|
| **1** | 9 patentes en `kb/sources_and_references.yaml` y `publication/references.bib` tenían marcador `Ver registro Google Patents` como autor; `solymar2009book` contenía duplicado `Oxford University PressOxford`; faltaban 4 citas metodológicas clave (Hanson & Hirshman 2002, Rosa 1908, Massarini & Kazimierczuk 1997, ICNIRP 2010). | Actualizado `engine/sync_crossref_ssot.py`: extraídos **inventores y titulares reales** desde `<meta name="DC.contributor">` de Google Patents para las 9 patentes (cero marcadores residuales), corregido `Oxford University Press` y añadidos los **4 DOIs verificados en vivo vía CrossRef/VPN** (`34` DOIs + `9` patentes = `43` entradas BibTeX). | ✅ **CERRADA** |
| **2** | Divergencias menores de documentación entre ficheros heredados: `config/geometry_spec.yaml` y `kb/parameters_master.yaml` conservaban parámetros antiguos (`20–50 kHz`, `r_w = 0,65 mm`); pequeñas diferencias en `AH-6` (`518,3` vs `522,2 g`), `MC Ctrl-I` (`39,72` vs `39,42 dB`) y `openV` (`11,74` vs `12,27 dB`); `resumen_piloto_nivel1.md` no advertía la reclasificación posterior de `H3`. | Sincronizados `config/geometry_spec.yaml`, `kb/parameters_master.yaml`, `docs/T-000_protocolo_prerregistro.md`, `auditoria_piloto.md`, `comparativa_configA_vs_B.md`, `factibilidad_nivel2.md` y `engine/build_summary_metrics.py` a fuente única (`522,2 g` AH-6, `174,1 g` AH-2, `537,9 g` Config. A, `39,42 dB` Ctrl-I unificado y rango `11,74–12,27 dB` en `openV`); añadido aviso de trazabilidad en `resumen_piloto_nivel1.md`. | ✅ **CERRADA** |
| **3** | Dependencia crítica del retorno coaxial central en `Att_5R` (`42,25` vs `29,33 dB`) y aproximación de alta frecuencia `Y = 0` (`-2,21%` en `k` vs Kelvin `100 kHz`) no explicitadas como requisitos/limitaciones formales en `summary_metrics.json`. | Añadidas explícitamente a `paper_framing.mandatory_limitations` en `engine/build_summary_metrics.py` → `publication/summary_metrics.json`, `docs/T-000_protocolo_prerregistro.md` y `estado.md`. | ✅ **CERRADA** |
| **4** | Nivel 2 (`+59,30 / +61,85 dB`, `r^-3.42`): requería dejar inequívocamente documentado que es una **comprobación de factibilidad frente a su propio modo en-fase** (no comparativa frente a baselines) y explicar la pendiente `r^-3.42` por el dipolo residual de la hélice discreta. | Actualizados `simulacion/salidas/factibilidad_nivel2.md`, `engine/build_summary_metrics.py` (`nivel2_feasibility.comparative_claim = false` + `slope_explanation`) y `estado.md`. | ✅ **CERRADA** |
| **5** | Ruta obsoleta `tests/verify_citations.py` en `patente_y_publicacion/estrategia_pi_y_publicacion.md` L30 y guías de alcance de citas para redacción de `T-199`. | Corregida ruta a `audit/verify_citations.py` y registradas las 4 reglas de higiene editorial de citas en la Sección 2 de este informe y en `estado.md`. | ✅ **CERRADA** |
