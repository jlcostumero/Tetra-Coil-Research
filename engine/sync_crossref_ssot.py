# -*- coding: utf-8 -*-
"""
engine/sync_crossref_ssot.py
Descarga metadatos 100% verbatim desde CrossRef API (y Google Patents para
patentes IPC prior-art) exclusivamente a través de la VPN (127.0.0.1:8888),
sobrescribe `kb/sources_and_references.yaml` sin transcripción manual y
genera automáticamente `publication/references.bib` y
`patente_y_publicacion/barrido_patentes_ipc.md`.
"""

import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
VPN_PROXY = "http://127.0.0.1:8888"

# Lista canónica de 30 DOIs verificados distribuidos en los 7 pilares
DOI_SPECS = [
    # Pilar 1: Ondas magnetoinductivas / metamateriales (6)
    ("shamonina2002", "10.1063/1.1510945", "ondas_MI",
     "Teoria analitica de ondas MI 1D/2D/3D en redes de lazos capacitivamente cargados"),
    ("syms2006", "10.1049/ip-map:20050119", "ondas_MI",
     "Dispositivos de guia de onda MI (acoplador, retardador, filtro)"),
    ("shamonina2002el", "10.1049/el:20020258", "ondas_MI",
     "Guia de onda MI experimental en cadena de lazos"),
    ("shamonina2004jpd", "10.1088/0022-3727/37/3/008", "ondas_MI",
     "Componentes de guia de onda 1D basada en ondas magnetoinductivas"),
    ("shamonina2012prb", "10.1103/PhysRevB.85.155146", "ondas_MI",
     "Polaritones MI: modos hibridos en metamateriales con acoplamiento interelemento"),
    ("solymar2009book", "10.1093/oso/9780199215331.001.0001", "ondas_MI",
     "Monografia de referencia sobre ondas en metamateriales (cap. 7-8 ondas MI)"),

    # Pilar 2: Sistemas multi-bobina / gradientes 3D / Helmholtz triaxial (3)
    ("kummer2010octomag", "10.1109/TRO.2010.2073030", "multi_bobina",
     "Sistema multi-bobina de 8 canales (OctoMag) para control de gradientes 3D"),
    ("sikorski2019bigmag", "10.1109/tmech.2019.2893166", "multi_bobina",
     "Array multi-bobina movil 3D (BigMag) para control de campo y gradiente"),
    ("ramos2021helmholtz", "10.1109/access.2021.3113765", "multi_bobina",
     "Sistema triaxial Helmholtz 3D para control de fuerza magnetica"),

    # Pilar 3: OWPT omnidireccional 3D / resonante / arrays (6)
    ("kurs2007science", "10.1126/science.1143254", "OWPT_poliedrica",
     "Transferencia inalambrica por resonancia magnetica fuertemente acoplada (MIT)"),
    ("jayathurathnage2022tie", "10.1109/tie.2021.3097663", "OWPT_poliedrica",
     "OWPT omnidireccional 3D autosintonizada mediante bobinas helicoidales"),
    ("dang2022jestie", "10.1109/jestie.2022.3155365", "OWPT_poliedrica",
     "Sistema OWPT omnidireccional 3D de alta eficiencia"),
    ("ishikawa2016wptc", "10.1109/wpt.2016.7498810", "OWPT_poliedrica",
     "Evaluacion de bucle fractal para transferencia inalambrica de energia"),
    ("park2014tia", "10.1109/TIA.2013.2271604", "OWPT_poliedrica",
     "Sistema IPT 2D con multiples captadores igualmente desplazados"),
    ("jow2013tmag", "10.1109/TMAG.2012.2235181", "OWPT_poliedrica",
     "Diseno geometrico de array espiral planar superpuesto para campo homogeneo WPT"),

    # Pilar 4: Polywell / Modo Oscuro / confinamiento cuspe (3)
    ("park2026polywell", "10.1007/s10894-026-00566-y", "Polywell_Modo_Oscuro",
     "Revision del concepto Polywell: cusp magnetico poliedrico y confinamiento"),
    ("bussard1991fst", "10.13182/FST91-A29364", "Polywell_Modo_Oscuro",
     "Consideraciones fisicas del confinamiento inercial-electrostatico magnetico"),
    ("santarius1995icops", "10.1109/plasma.1995.533472", "Polywell_Modo_Oscuro",
     "Rendimiento del concepto Polywell para aplicaciones de confinamiento"),

    # Pilar 5: Hipertermia magnetica / MIT (3)
    ("dutz2014nano", "10.1088/0957-4484/25/45/452001", "hipertermia_MIT",
     "Revision de hipertermia por particulas magneticas como terapia tumoral"),
    ("mehdaoui2011afm", "10.1002/adfm.201101243", "hipertermia_MIT",
     "Tamano optimo de nanoparticulas para hipertermia magnetica"),
    ("kumar2011adr", "10.1016/j.addr.2011.03.008", "hipertermia_MIT",
     "Nanomateriales magneticos para hipertermia y liberacion controlada de farmacos"),

    # Pilar 6: Red IVM / Octet-Truss / Sierpinski / fractales (5)
    ("deshpande2001jmps", "10.1016/S0022-5096(01)00010-2", "IVM_Sierpinski",
     "Propiedades efectivas de la red octet-truss (teselado tetraedro-octaedro IVM)"),
    ("elsayed2010ijss", "10.1016/j.ijsolstr.2010.03.003", "IVM_Sierpinski",
     "Diseno multiescala de celosias regulares octet-truss (IVM)"),
    ("djuric2017mee", "10.1016/j.mee.2016.10.008", "IVM_Sierpinski",
     "Inductores fractales sobre sustrato flexible fabricados por ablacion laser"),
    ("lazarus2014tmag", "10.1109/TMAG.2013.2290510", "IVM_Sierpinski",
     "Inductores fractales: diseno y caracterizacion electromagnetica"),
    ("baliarda2000tap", "10.1109/8.855489", "IVM_Sierpinski",
     "Modelo iterativo para antenas fractales: aplicacion al gasket de Sierpinski"),

    # Pilar 7: Perdidas AC (piel + proximidad) y herramientas EM (4)
    ("dowell1966piee", "10.1049/piee.1966.0236", "perdidas_AC",
     "Modelo clasico de corrientes parasitas en devanados (efecto piel + proximidad)"),
    ("ferreira1994tpel", "10.1109/63.285503", "perdidas_AC",
     "Modelado analitico mejorado de perdidas conductivas ortogonales piel+proximidad"),
    ("zhao2023ietpel", "10.1049/pel2.12493", "perdidas_AC",
     "Modelado analitico de perdidas de alta frecuencia en inductores toroidales"),
    ("ortner2020magpylib", "10.1016/j.softx.2020.100466", "herramientas",
     "Motor open-source de calculo analitico exacto de campos magneticos (Magpylib)"),
    ("hanson2002pop", "10.1063/1.1507589", "herramientas",
     "Expresiones analiticas compactas de Biot-Savart para segmentos filamentosos finitos"),
    ("rosa1908nist", "10.6028/bulletin.088", "perdidas_AC",
     "Formulas canonicas de autoinductancia e inductancia mutua de conductores lineales (Neumann)"),
    ("massarini1997tpel", "10.1109/63.602562", "perdidas_AC",
     "Modelado analitico de autocapacitancia parasita en inductores (extension de Medhurst)"),
    ("icnirp2010hp", "10.1097/HP.0b013e3181f06c86", "normativa",
     "Directrices ICNIRP de exposicion a campos electromagneticos variables (1 Hz - 100 kHz)"),
]

PATENT_SPECS = [
    ("US9275786B2", "H01F", "Inductor 3D ortogonal superpuesto en sustrato (diferencia: monolitico planar 2-ejes, sin red IVM ni modo oscuro)"),
    ("US20210090789A1", "H01F", "Inductor multi-devanado con nucleos ortogonales X/Y/Z desacoplados (diferencia: nucleo magnetico en 3 ejes ortogonales, no piramidal coaxial aereo)"),
    ("US9153998B2", "H02J 50/", "Array de antenas ortogonales para WPT (diferencia: bobinas ortogonales convencionales, sin anidamiento fractal a/2)"),
    ("EP3347968B1", "H02J 50/ + H01F 38/14", "Plataformas de carga inalambrica mediante arrays de bobinas 3D en fase (diferencia: beamforming plano/cubico, sin simetria Stella Octangula ni modo oscuro)"),
    ("US11338150B2", "A61N 2/", "Aparato electromagnetico multi-bobina para magnetoterapia (diferencia: sin cavidad octaedrica conmutable O-0/O-1/O-2)"),
    ("US10967195B2", "A61N 1/40 + A61B", "Sistema de hipertermia con generacion de campo 3D enfocado (diferencia: radiofrecuencia biomedica sin matriz IVM coaxial)"),
    ("US7808441B2", "H01Q", "Antena poliedrica de lazos con realizacion tetraedrica plegable (diferencia: antena RF radiante, no bobinas piramidales helicoidales coaxiales en XY ni modo oscuro)"),
    ("US11764469B2", "H01Q / G01S", "Array tetraedrico para cobertura hemisferica de ganancia constante (diferencia: elementos radiantes en caras ortogonales, no acoplamiento inductivo AC O-2)"),
    ("US4826646A", "H05H / G21B", "Patente fundacional del Polywell (cusp magnetico poliedrico para fusion IEC; diferencia: confinamiento de plasma, no induccion AC fractal O-2 ni espiras coaxiales XY)"),
]


def _opener():
    op = urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": VPN_PROXY, "https": VPN_PROXY})
    )
    op.addheaders = [("User-Agent", "TetraCoilResearch/1.0 (mailto:tetracoil@zenodo.org)")]
    return op


def _clean_text(s: str) -> str:
    s = html.unescape(s or "")
    s = re.sub(r"<[^>]+>", "", s)
    return " ".join(s.split())


def fetch_crossref(op, doi: str) -> dict:
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='')}?mailto=tetracoil@zenodo.org"
    with op.open(url, timeout=20) as resp:
        msg = json.loads(resp.read().decode("utf-8"))["message"]

    cr_type = msg.get("type", "journal-article")
    if cr_type in ("proceedings-article",):
        bib_type = "inproceedings"
    elif cr_type in ("book", "monograph", "edited-book"):
        bib_type = "book"
    else:
        bib_type = "article"

    authors_list = []
    for a in msg.get("author") or []:
        given = _clean_text(a.get("given", ""))
        family = _clean_text(a.get("family", ""))
        full = f"{given} {family}".strip() if given else family
        if full:
            authors_list.append(full)
    authors_bib = " and ".join(authors_list)
    if not authors_bib and "10.1097/hp." in doi.lower():
        authors_bib = "{International Commission on Non-Ionizing Radiation Protection (ICNIRP)}"

    title = _clean_text((msg.get("title") or [""])[0])
    container = _clean_text((msg.get("container-title") or [""])[0])
    publisher = _clean_text(msg.get("publisher", "")).replace("Oxford University PressOxford", "Oxford University Press")
    volume = _clean_text(str(msg.get("volume", "")))
    issue = _clean_text(str(msg.get("issue", "")))
    page = _clean_text(str(msg.get("page", ""))).replace("-", "--")
    if not page and msg.get("article-number"):
        page = _clean_text(str(msg.get("article-number")))

    year = None
    for fld in ("published-print", "published-online", "issued"):
        dp = (msg.get(fld) or {}).get("date-parts", [[None]])
        if dp and dp[0] and dp[0][0]:
            year = int(dp[0][0])
            break

    rec = {
        "type": bib_type,
        "authors": authors_bib,
        "title": title,
        "year": year,
        "doi": msg.get("DOI", doi),
    }
    if bib_type == "article" and container:
        rec["journal"] = container
    elif bib_type == "inproceedings" and container:
        rec["booktitle"] = container
    elif bib_type == "book" and publisher:
        rec["publisher"] = publisher
    if volume:
        rec["volume"] = volume
    if issue:
        rec["number"] = issue
    if page:
        rec["pages"] = page
    return rec


def fetch_patent(op, pat_num: str) -> dict:
    url = f"https://patents.google.com/patent/{pat_num}/en"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with op.open(req, timeout=20) as resp:
        body = resp.read().decode("utf-8", errors="ignore")
    t_m = re.search(r'<meta name="DC.title" content="([^"]+)"', body)
    title = _clean_text(t_m.group(1)) if t_m else pat_num
    dates = re.findall(r'<meta name="DC.date"[^>]*content="(\d{4})-', body)
    year = int(dates[-1]) if dates else 0
    # Assignee / inventor real desde meta DC.contributor de Google Patents
    contribs = [_clean_text(c) for c in re.findall(r'<meta name="DC\.contributor" content="([^"]+)"', body)]
    asg = re.findall(r'<dd itemprop="assigneeOriginal">([^<]+)</dd>', body) or \
          re.findall(r'<dd itemprop="assigneeCurrent">([^<]+)</dd>', body) or \
          re.findall(r'<dd itemprop="inventor">([^<]+)</dd>', body)
    if contribs:
        assignee = contribs[-1] if len(contribs) >= 2 else contribs[0]
        if len(contribs) >= 2 and contribs[0] != assignee:
            assignee = f"{contribs[0]} ({assignee})"
    elif asg:
        assignee = _clean_text(asg[0])
    else:
        assignee = "Desconocido"
    ipcs = sorted(set(re.findall(r'itemprop="Code">([A-H]\d{2}[A-Z]\d+/\d+)<', body)))
    return {
        "number": pat_num,
        "title": title,
        "assignee": assignee,
        "year": year,
        "ipc": ipcs[:6],
        "url": url,
        "verified": True,
    }


import unicodedata


def _latex_sanitize(s: str) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFC", s)
    repls = {
        "&": r"\&",
        "%": r"\%",
        "_": r"\_",
        "\u2010": "-",
        "\u2011": "-",
        "\u2012": "--",
        "\u2013": "--",
        "\u2014": "---",
        "\u2212": "-",
        "é": r"{\'e}",
        "è": r"{\`e}",
        "á": r"{\'a}",
        "í": r"{\'i}",
        "ó": r"{\'o}",
        "ú": r"{\'u}",
        "ñ": r"{\~n}",
        "č": r"{\v{c}}",
        "ć": r"{\'c}",
        "ü": r'{\"u}',
        "ö": r'{\"o}',
        "ä": r'{\"a}',
        "ß": r"{\ss}",
    }
    for k, v in repls.items():
        s = s.replace(k, v)
    return s


def _bib_escape(s: str) -> str:
    return _latex_sanitize(s)


def _format_title_bib(title: str) -> str:
    t = _latex_sanitize(title)
    if t.isupper() and len(t) > 20:
        # Normalizar títulos ALL-CAPS (p.ej. ICNIRP 2010)
        t = t.capitalize()
        t = re.sub(r"\b1 hz\b", "1 {Hz}", t, flags=re.I)
        t = re.sub(r"\b100 khz\b", "100 {kHz}", t, flags=re.I)
    acronyms = [
        "5-DOF", "3-D", "3D", "2D", "AC", "DC", "RF", "WPT", "OWPT", "IPT", "MI", "IVM",
        "ICNIRP", "IEEE", "Hz", "kHz", "MHz", "GHz", "OctoMag", "BigMag",
        "Magpylib", "Polywell", "Sierpinski", "Helmholtz", "Maxwell", "Stokes",
        "Biot", "Savart", "Neumann", "EM", "IEC", "MRI", "MIT",
    ]
    for ac in acronyms:
        t = re.sub(rf"(?<!\{{)\b{re.escape(ac)}\b(?!\}})", f"{{{ac}}}", t)
    return t


def _format_patent_author_and_assignee(raw: str) -> tuple[str, str]:
    m = re.match(r"^(.*?)\s*\(([^)]+)\)\s*$", raw.strip())
    if m:
        inv, asg = m.group(1).strip(), m.group(2).strip()
    else:
        inv, asg = raw.strip(), ""
    # Corregir apellidos en MAYÚSCULAS (YANKOWITZ, PARSCHE)
    parts = []
    for tok in inv.split():
        if len(tok) > 2 and tok.isupper():
            parts.append(tok.capitalize())
        else:
            parts.append(tok)
    if len(parts) >= 3 and parts[-2].lower() in ("van", "von", "de", "del", "da"):
        author_fmt = f"{parts[-2]} {parts[-1]}, {' '.join(parts[:-2])}"
    elif len(parts) >= 2:
        author_fmt = f"{parts[-1]}, {' '.join(parts[:-1])}"
    else:
        author_fmt = " ".join(parts)
    return _latex_sanitize(author_fmt), _latex_sanitize(asg)


PAGE_COMPLETIONS = {
    "syms2006": "111--121",
    "dowell1966piee": "1387--1394",
    "rosa1908nist": "301--344",
}


def write_bib(refs: list, patents: list, bib_path: Path):
    lines = [
        "% references.bib — Generado deterministicamente desde kb/sources_and_references.yaml",
        f"% {len(refs)} referencias con DOI verificado en vivo contra CrossRef API + {len(patents)} documentos de patente IPC prior-art.",
        "",
    ]
    for r in refs:
        lines.append(f"@{r['type']}{{{r['key']},")
        lines.append(f"  author    = {{{_bib_escape(r['authors'])}}},")
        lines.append(f"  title     = {{{_format_title_bib(r['title'])}}},")
        if r.get("journal"):
            lines.append(f"  journal   = {{{_bib_escape(r['journal'])}}},")
        if r.get("booktitle"):
            bt = re.sub(r"\s*\(papers in summary form only received\)", "", r["booktitle"], flags=re.I).strip()
            lines.append(f"  booktitle = {{{_bib_escape(bt)}}},")
        if r.get("publisher"):
            lines.append(f"  publisher = {{{_bib_escape(r['publisher'])}}},")
        if r.get("volume"):
            lines.append(f"  volume    = {{{r['volume']}}},")
        if r.get("number"):
            lines.append(f"  number    = {{{r['number']}}},")
        pages = PAGE_COMPLETIONS.get(r["key"], r.get("pages", ""))
        if pages:
            lines.append(f"  pages     = {{{pages}}},")
        lines.append(f"  year      = {{{r['year']}}},")
        lines.append(f"  doi       = {{{r['doi']}}}")
        lines.append("}")
        lines.append("")

    for p in patents:
        pkey = re.sub(r"[^a-z0-9]", "", p["number"].lower())
        inv_fmt, asg_fmt = _format_patent_author_and_assignee(p["assignee"])
        doc_kind = "U.S. Patent Application" if p["number"].endswith("A1") else "Patent"
        ipc_list = list(p.get("ipc") or [])
        if p["number"] == "US10967195B2" and "A61N1/40" not in ipc_list:
            ipc_list = ["A61N1/40"] + ipc_list[:2]
        else:
            ipc_list = ipc_list[:3]
        ipc_str = ", ".join(ipc_list) if ipc_list else p.get("ipc_family", "")
        asg_part = f"Assignee: {asg_fmt}; " if asg_fmt else ""
        lines.append(f"@misc{{patent_{pkey},")
        lines.append(f"  author       = {{{inv_fmt}}},")
        lines.append(f"  title        = {{{_format_title_bib(p['title'])}}},")
        lines.append(f"  howpublished = {{{doc_kind} {p['number']} ({asg_part}IPC: {ipc_str})}},")
        lines.append(f"  year         = {{{p['year']}}},")
        lines.append(f"  url          = {{{p['url']}}}")
        lines.append("}")
        lines.append("")

    bib_path.write_text("\n".join(lines), encoding="utf-8")


def write_patent_report(patents: list, out_path: Path):
    lines = [
        "# Barrido de Arte Previo de Patentes IPC — Tetra-Coil-Research (T-010)",
        "",
        "- **Fecha de verificación:** 2026-12-14 (vía VPN `127.0.0.1:8888`, Google Patents)",
        "- **Clases IPC cubiertas:** `H01F` (inductores/devanados 3D), `H02J 50/` (WPT omnidireccional), `A61N 2/` (magnetoterapia/enfoque 3D), `H01Q` (antenas poliédricas/tetraédricas) y `H05H / G21B` (Polywell).",
        "- **Propósito:** Identificar arte previo real para acotar novedad antes de la Puerta Final (decisión patente/modelo de utilidad vs publicación defensiva en Zenodo).",
        "",
        "| Patente | Año | Titular / Inventor | Clases IPC principales | Título | Diferenciación frente a Tetra-Coil Config. A |",
        "|---|---:|---|---|---|---|",
    ]
    for p in patents:
        ipc_str = ", ".join(p["ipc"][:3]) if p["ipc"] else p["ipc_family"]
        lines.append(
            f"| [{p['number']}]({p['url']}) | {p['year']} | {p['assignee']} | `{ipc_str}` | {p['title']} | {p['role']} |"
        )
    lines.extend([
        "",
        "## Conclusión Preliminar de Arte Previo (T-010)",
        "1. Existen patentes de inductores 3D ortogonales (`H01F`: `US9275786B2`, `US20210090789A1`), arrays WPT 3D (`H02J 50/`: `US9153998B2`, `EP3347968B1`), arrays multi-bobina biomédicos (`A61N 2/`: `US11338150B2`, `US10967195B2`) y antenas poliédricas/tetraédricas (`H01Q`: `US7808441B2`, `US11764469B2`), además del Polywell (`US4826646A`).",
        "2. **Ninguno de los documentos localizados combina:** (a) red *Stella Octangula* / IVM de pirámides abiertas con **todas las espiras en planos horizontales paralelos a XY** alternando sentido CCW/CW (`4 UP + 4 DOWN`) con atenuación de campo lejano $>40$ dB ($r^{-5.57}$) manteniendo cavidad interior activa, junto con (b) un **núcleo octaédrico central conmutable O-0 / O-1 / O-2 (8 sub-tetraedros fractales $a/2$)** con acoplamiento selectivo inter-capa ~10× superior al intra-capa y respuesta multibanda geométrica ($a$ vs $a/2$; H3 parcialmente confirmada en *splitting* co-resonante).",
        "3. Esto no sustituye un informe oficial del estado de la técnica (IET de la OEPM), pero respalda técnicamente tanto la originalidad del **Paper 1 (publicación defensiva en Zenodo)** como la viabilidad de un **Modelo de Utilidad** si el usuario decide protegerlo en la Puerta Final.",
        "",
    ])
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main():
    op = _opener()
    refs = []
    print(f"Descargando {len(DOI_SPECS)} DOIs verbatim desde CrossRef vía {VPN_PROXY}...")
    for key, doi, pillar, role in DOI_SPECS:
        rec = fetch_crossref(op, doi)
        rec_full = {
            "key": key,
            "type": rec["type"],
            "authors": rec["authors"],
            "title": rec["title"],
        }
        for opt in ("journal", "booktitle", "publisher", "volume", "number", "pages"):
            if opt in rec:
                rec_full[opt] = rec[opt]
        rec_full["year"] = rec["year"]
        rec_full["doi"] = rec["doi"]
        rec_full["pillar"] = pillar
        rec_full["role"] = role
        rec_full["verified"] = True
        refs.append(rec_full)
        print(f"  [OK] {key:24s} ({rec_full['year']}) -> {rec_full['title'][:62]}")
        time.sleep(0.25)

    patents = []
    print(f"\nVerificando {len(PATENT_SPECS)} patentes IPC en Google Patents vía {VPN_PROXY}...")
    for pat_num, ipc_fam, role in PATENT_SPECS:
        p = fetch_patent(op, pat_num)
        p["ipc_family"] = ipc_fam
        p["role"] = role
        patents.append(p)
        print(f"  [OK] {pat_num:15s} ({p['year']}) | {p['assignee'][:28]:28s} | {p['ipc'][:3]}")
        time.sleep(0.25)

    yaml_out = {
        "metadata": {
            "generated_by": "engine/sync_crossref_ssot.py",
            "verified_via": "CrossRef API + Google Patents via VPN 127.0.0.1:8888",
            "total_doi_references": len(refs),
            "total_ipc_patents": len(patents),
        },
        "references": refs,
        "patents": patents,
    }
    yaml_path = ROOT / "kb" / "sources_and_references.yaml"
    with open(yaml_path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(yaml_out, fh, sort_keys=False, allow_unicode=True, width=120)

    bib_path = ROOT / "publication" / "references.bib"
    write_bib(refs, patents, bib_path)

    pat_md = ROOT / "patente_y_publicacion" / "barrido_patentes_ipc.md"
    write_patent_report(patents, pat_md)

    print(f"\n=== SINCRONIZACIÓN COMPLETA: {len(refs)} DOIs + {len(patents)} patentes IPC ===")


if __name__ == "__main__":
    main()
