# Publicaciones y Ediciones Multilingües / Multi-Language Publications (`TC-2026-01`)

Esta carpeta centraliza el manuscrito científico canónico del **Documento 1** (*Tetra-Coil-Research*, TRL 2–3), sus **ediciones traducidas por idioma** y los activos compartidos bajo el principio **Single Source of Truth (SSOT)** para garantizar que todas las versiones lingüísticas compartan exactamente las mismas cifras, macros, citas bibliográficas y figuras.

---

## 1. Catálogo de Ediciones por Idioma

| Código | Idioma | Estado | Manuscrito PDF | Fuente LaTeX | Notas |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`en`** | English *(Canónica)* | **Camera-Ready (v1.4)** | [`paper_tetra_coil.pdf`](paper_tetra_coil.pdf) | [`paper_tetra_coil.tex`](paper_tetra_coil.tex) | Versión de referencia para Zenodo DOI #1 y revisión internacional. |
| **`es`** | Español | **Camera-Ready (v1.4)** | [`translations/es/paper_tetra_coil_es.pdf`](translations/es/paper_tetra_coil_es.pdf) | [`translations/es/paper_tetra_coil_es.tex`](translations/es/paper_tetra_coil_es.tex) | Traducción íntegra en español + [`resumen_ejecutivo_es.md`](resumen_ejecutivo_es.md). |

> **Idiomas futuros (`fr`, `de`, `pt`, `zh`, `ja`, etc.):** El directorio [`translations/`](translations/) está preparado para alojar nuevas traducciones siguiendo la convención `translations/<lang>/paper_tetra_coil_<lang>.tex` sin duplicar datos ni figuras.

---

## 2. Activos SSOT Compartidos (Cero Duplicación entre Idiomas)

Todas las ediciones idiomáticas consumen exactamente los mismos ficheros raíz dentro de `publication/`:

- **`metrics_macros.tex`** — Macros LaTeX deterministas generadas algorítmicamente desde [`summary_metrics.json`](summary_metrics.json) (prohibido escribir cifras manualmente en las traducciones).
- **`references.bib`** — Bibliografía BibTeX verificada en vivo contra CrossRef y patentes IPC (`43` referencias).
- **`figures/`** — Figuras vectoriales (`.pdf`) y renders 3D Cycles (`.png`) compartidos por todas las ediciones.
- **`data_dictionary.md`** — Diccionario de variables y métricas del conjunto de datos reproducible.
- **`manifest.json`** — Manifiesto criptográfico SHA-256 de integridad y reproducibilidad.

---

## 3. Cómo Compilar y Auditar una Edición (o Añadir un Nuevo Idioma)

### Compilación reproducible (Tectonic en Docker)
El script [`scripts/compile_paper.py`](scripts/compile_paper.py) monta `publication/` como directorio de trabajo, permitiendo compilar tanto la edición canónica como cualquier subdirectorio en `translations/<lang>/`:

```bash
# Edición canónica en inglés
python3 publication/scripts/compile_paper.py --tex publication/paper_tetra_coil.tex

# Edición en español
python3 publication/scripts/compile_paper.py --tex publication/translations/es/paper_tetra_coil_es.tex
```

### Auditoría editorial y consistencia SSOT
Cada traducción debe superar el mismo gate de calidad (`0` `Overfull \hbox > 5.0pt`, `100%` macros `\Metric*` resueltas, `100%` citas BibTeX resueltas, `0` referencias rotas y `0` rutas locales):

```bash
python3 audit/audit_consistency.py \
  --tex publication/translations/es/paper_tetra_coil_es.tex \
  --bib publication/references.bib \
  --macros publication/metrics_macros.tex
```

### Guía rápida para añadir un nuevo idioma (`<lang>`)
1. Crear la carpeta `publication/translations/<lang>/`.
2. Copiar `publication/paper_tetra_coil.tex` como `publication/translations/<lang>/paper_tetra_coil_<lang>.tex`.
3. Configurar `babel` (o `polyglossia` si el idioma usa escritura no latina, p. ej. `zh`/`ja`) manteniendo `\sisetup{output-decimal-marker={.}}` para preservar la coherencia con `metrics_macros.tex`.
4. Traducir únicamente la prosa, cabeceras, pies y leyendas; **conservar intactas** todas las macros `\Metric*`, claves `\cite{...}`, etiquetas `\label{...}` y rutas de figuras.
5. Compilar con `compile_paper.py`, auditar con `audit_consistency.py` y registrar el idioma en la tabla superior.

---

## 4. Licencia y Empaquetado
- Manuscritos y figuras: **CC-BY-4.0**
- Código fuente SSOT: **MIT**
- Conjuntos de datos reproducibles: **CC0-1.0**
- Empaquetado limpio para Zenodo/GitHub: `python3 publication/scripts/build_release_package.py`
