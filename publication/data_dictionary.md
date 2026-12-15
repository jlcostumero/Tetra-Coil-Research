# Diccionario de Datos (`data_dictionary.md`)

Describe todos los conjuntos de datos reproducibles generados por `simulacion/` (Fase `T-020`) y auditados en `T-030` (`manifest.json` SHA-256).

| Fichero CSV / JSON | Contenido | Unidades |
| :--- | :--- | :--- |
| `simulacion/salidas/matriz_M_nivel1_*.csv` | Matriz de inductancia propia y mutua $M_{ij}$ módulo-módulo (O-0: $8\times 8$, O-1: $9\times 9$, O-2: $16\times 16$) | H (Henrios) |
| `simulacion/salidas/matriz_k_nivel1_*.csv` | Matriz de coeficientes de acoplamiento $k_{ij} = M_{ij}/\sqrt{L_i L_j}$ | Adimensional |
| `simulacion/salidas/matriz_M_nivel2_64.csv` | Matriz de inductancia mutua $64\times 64$ (y $78\times 78$ con 14 octaedros) | H |
| `simulacion/salidas/campo_3d_*.csv` | Campos $(B_x, B_y, B_z)$, $|\vec{B}|$ y $|\nabla B|$ en cortes `XZ`, `XY` y cavidad libre | T, T/m |
| `simulacion/salidas/modo_oscuro_campo_lejano.csv` | Decaimiento de $|\vec{B}(r)|$ de $r=1R$ a $10R$ (en fase vs Modo Oscuro vs dipolo XYZ) | T, dB |
| `simulacion/salidas/ac_barrido_frecuencia_*.csv` | Respuesta en frecuencia $V_i(\omega), I_i(\omega), \eta(\omega)$ (mode splitting y doble banda O-2) | Hz, V, A, % |
| `simulacion/salidas/ac_tiempo_activas_pasivas_*.csv` | Ondas temporales $V_i(t), I_i(t), P(t)$ en régimen estacionario, batido resonante y alternancia | s, V, A, W |
| `simulacion/salidas/comparativa_xyz.csv` | Comparativa normalizada a igual potencia $I^2R$ frente a 3 bobinas Helmholtz XYZ | Varias |
| `publication/summary_metrics.json` | Métricas SSOT inyectadas automáticamente en `publication/metrics_macros.tex` | Varias |
