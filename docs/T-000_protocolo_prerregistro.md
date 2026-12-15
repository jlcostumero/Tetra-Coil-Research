# T-000 — Protocolo y Prerregistro Metodológico (v1.2 — con Criterios de Refutación y Piloto Fail-Fast)

- **Estado:** ✅ Listo para **Piloto Rápido Nivel 1** tras revisión crítica pre-simulación (2026-12-14)
- **Proyecto:** `Tetra-Coil-Research` (Publicación independiente Zenodo + GitHub + ORCID)
- **Panel de control en vivo:** `http://127.0.0.1:8390` (`panel/arrancar_panel.sh` / `.bat`)

---

## 1. Estrategia *Fail-Fast* y Alcance Acotado (Revisión Crítica Incorporada)

Para evitar dispersión combinatoria y validar si la física justifica el paper antes de invertir en 64 módulos y redacción:

1. **Hito Inmediato Obligatorio — Piloto Rápido Nivel 1 (`simulacion/piloto_nivel1.py`):**
   - Evaluar primero **Nivel 1 (8 módulos, Config. A Coaxial XY `+Z/-Z`)** en sus 3 modos de núcleo (**O-0 hueco**, **O-1 bobina octaédrica**, **O-2 8 sub-tetraedros $a/2$**) frente a la **línea base de 3 bobinas ortogonales XYZ (Helmholtz 3D)** normalizadas a **igual potencia óhmica $I^2 R$**.
   - Incluir **análisis Monte Carlo de tolerancias reales** ($\pm 1\%, \pm 2\%, \pm 5\%$ en corriente/inductancia/capacitancia) y estimación analítica de **efecto piel + efecto proximidad (Dowell/Ferreira)** en $R_{\text{AC}}(f)$ (evaluando explícitamente el impacto de las holguras de `1.39–1.76 mm`).
   - **Decisión post-piloto (Puerta Humana 2):** Con números reales en mano, se decide si el **Documento 1** se centra en **Nivel 1 (Config. A + O-0/O-1/O-2 + Config. B comparativa + Monte Carlo)** dejando **Nivel 2 (64 módulos)** como sección acotada de escalado (o Paper futuro).
2. **Programa de 2 Documentos Separados en Zenodo:**
   - **Documento 1 (Paper Teórico-Computacional — DOI #1, 6 bloques):** arquitectura SSOT (diagramas vectoriales acotados + Blender), metodología EM/AC, resultados cuantitativos (campos 3D, matrices $\mathbf{M}$, curvas temporales $V(t)/I(t)$ activas vs pasivas, Modo Oscuro con Monte Carlo, comparativa XYZ), aplicaciones vinculadas a métricas + límites honestos, y hoja de ruta.
   - **Documento 2 (Diseño Constructivo MVP y Ensayo de Banco — DOI #2, separado):** prototipo físico, electrónica 8 canales, BOM, cálculo térmico y contraste medido vs simulado.
3. **Out-of-Scope:** hipótesis especulativas no verificadas (efectos de vacío/Casimir, energía ambiental o generación autoexcitada), Variante PCB plana 1A como arquitectura principal, y puntas hacia adentro (`varB_int_d3`).

---

## 2. Hipótesis Confirmatorias Cuantitativas y Criterios de Refutación (Pre-Registrados)

Cada hipótesis tiene un **umbral numérico verificable** antes de ejecutar el piloto; si no se cumple, **se reporta honestamente como refutada**:

| ID | Hipótesis Confirmatoria | Métrica y Normalización | Criterio de Éxito (Confirmada) | Criterio de Refutación |
| :---: | :--- | :--- | :--- | :--- |
| **$H_1$** | **Ventaja de gradiente / enfoque en cavidad (Config. A vs XYZ):** la geometría piramidal 3D genera mayor gradiente local $|\nabla B|$ o mayor relación foco/fondo en la cavidad interior que 3 bobinas Helmholtz XYZ a igual potencia disipada $I^2 R_{\text{AC}}$. | $|\nabla B|_{\text{pico}} / \sqrt{P}$ y contraste foco/fondo en $r < 0.7\,r_{\text{cav}}$ | Ganancia $\ge +25\%$ frente a 3 bobinas XYZ a igual $I^2 R_{\text{AC}}$ (compensando el $+28.6\%$ de longitud de conductor triangular) | Ganancia $< +15\%$ o pérdida neta tras incluir $R_{\text{AC}}$ (piel + proximidad) |
| **$H_2$** | **Confinamiento robusto en Modo Oscuro (con tolerancias reales):** la simetría alternada `4 UP + 4 DOWN` anula el dipolo neto ($\vec{m}_{\text{tot}} = 0$ ideal, caída $\ge r^{-4}$) y mantiene atenuación significativa en campo lejano bajo tolerancias reales de fabricación. | Atenuación $|\vec{B}_{\text{Dark}}(r)| / |\vec{B}_{\text{Dipolo}}(r)|$ a $r = 5R$ y $10R$, manteniendo $|\vec{B}_{\text{interno}}| \ge 30\%$ del caso en fase | $\ge 20\text{ dB}$ en geometría ideal **y** $\ge 12\text{ dB}$ en percentil 95 de Monte Carlo ($\pm 2\%$ en $I, L, C$) a $r = 5R$ | Atenuación $< 12\text{ dB}$ a $r = 5R$ bajo tolerancias $\pm 2\%$, o colapso del campo interno útil ($< 20\%$) |
| **$H_3$** | **Inducción AC activa/pasiva y doble banda fractal en núcleo O-2 ($a/2$):** anidar los 8 sub-tetraedros $a/2$ (O-2) dentro del octaedro produce acoplamiento AC medible y una respuesta resonante multibanda claramente diferenciada respecto a O-0 y O-1, observable en $V_{\text{pasiva}}(t)$ y $H(\omega)$. | Coeficiente de acoplamiento efectivo $k_{\text{ext-int}}$, eficiencia $\eta(\omega)$, separación de bandas $\Delta f / f_0$ y estabilidad Monte Carlo ($\pm 2\%$) | $k_{\text{ext-int}} \ge 0.05$, picos resonantes distinguibles ($\Delta f / f_0 \ge 15\%$) y envolvente de batido/inducción en $V_{\text{pasiva}}(t)$ reproducible bajo $\pm 2\%$ | $k_{\text{ext-int}} < 0.02$ o destrucción total de los picos/batido bajo tolerancias de $\pm 2\%$ |

---

## 3. Protocolo de Validación Obligatorio del Simulador (`T-030` QA)
Ningún resultado del piloto o de `T-020` se acepta sin pasar:
1. `tests/test_geometry_core.py` (cero colisiones, diedro $70.5288^\circ$, bases en XY).
2. `tests/test_math_formulas.py`: Biot-Savart exacto (`magpylib`) vs solución analítica cerrada en triángulo de 3 segmentos (error $< 0.1\%$), convergencia de Neumann al duplicar subdivisiones ($< 0.5\%$), reciprocidad $M_{ij} = M_{ji}$, y balance de potencia $P_{\text{in}} = P_{\text{load}} + P_{\text{Joule}} + dE_{\text{mag+elec}}/dt$ en `solve_ivp`.
3. Búsqueda de estado del arte (`T-010` vía `web_vpn`, 15–25 DOIs verificados + patentes IPC `H01F`/`H02J 50/`/`A61N 2/`) **antes** de redactar o decidir PI.

---

## 4. Adenda de Auditoría Adversarial — Bloque 0 (2026-12-15, sin alterar umbrales)
Tras ejecutar la auditoría adversarial completa de 9 puntos (`simulacion/auditoria_piloto.py` → `simulacion/salidas/auditoria_piloto.md`), los umbrales de la §2 permanecen **intactos** y se congelan las siguientes acotaciones obligatorias para el Paper 1:
- **H1 (`CONFIRMADA con matiz`):** `O-0_hueco_oscuro` supera a todas las líneas base XYZ justas (igual masa, hilo grueso, igual envolvente) en gradiente (`+34.6%` a `+312.3%`) y foco/fondo (`+200%` a `+775%`) en $r \in \{25, 35, 45\}\text{ mm}$. **Acotación:** `O-1` y `O-2` se excluyen de H1 en cavidad libre (sus picos eran proximidad $1/r^2$ al cobre); `O-0_enfase` rinde más gradiente en $r = 35\text{ mm}$ perdiendo el Modo Oscuro; XYZ triaxial mantiene ventaja en campo uniforme (`B_cav/√P`).
- **H2 (`CONFIRMADA con requisito de control de corriente`):** atenuación `+42.25 dB` (`5R`) y `+57.73 dB` (`10R`), decaimiento hexadecapolar real (`SNR = 10¹²`), **`+38.00 dB` (`5R`) / `+47.46 dB` (`10R`) superior a un gradiómetro anti-Helmholtz activo de 6 bobinas con $m=0$ (`AH-6_activo`; nota explícita: `AH-6` emplea `6` canales y `522.2 g` de cobre frente a `8` canales y `537.9 g` en Config. A con retorno coaxial)**, y **`p05 = +39.42 dB`** (`N=100` unificado; `+39.72 dB` en `N=120`) bajo tolerancias mecánicas ($\pm 0.2\text{ mm}, \pm 0.5^\circ$) + eléctricas ($\pm 2\%$) con **control de corriente**; la excitación en tensión en lazo abierto cae al borde del umbral (`p05 ≈ 11.74–12.27 dB`), convirtiendo el control de corriente y el **retorno coaxial por el eje central** en requisitos obligatorios de diseño.
- **H3 (`PARCIALMENTE CONFIRMADA`):** $k_{\text{ext-int}} = 0.0959$ (`9.8×` el acoplo intra-capa), $\eta_{\max} = 47.2\%$ (`R_load = 0.10 Ω`) y $C_p$ parásita despreciable (`< 0.002%` a `100 kHz`). **Reclasificación honesta:** la separación $\Delta f / f_0 = 149.3\%$ (`99.6` vs `248.9 kHz`) procede de la **escala geométrica fractal $a$ vs $a/2$** con $C$ uniforme, mientras que el *mode splitting* puro por acoplo mutuo en co-resonancia es **`9.6–12.3%`** (por debajo del umbral del `15%`), y así se reportará en el Paper 1.
