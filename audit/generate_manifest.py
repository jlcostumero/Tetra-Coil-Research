# -*- coding: utf-8 -*-
"""
audit/generate_manifest.py — Manifiesto Criptográfico SHA-256 de Reproducibilidad (T-030).

Calcula hashes SHA-256 reales de todos los ficheros fuente, simulaciones, salidas,
bibliografía y figuras de `Tetra-Coil-Research` y guarda `publication/manifest.json`.
Con `--verify` comprueba integridad 100% contra el manifiesto guardado.
"""

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent

GLOB_PATTERNS = [
    "CITATION.cff",
    ".zenodo.json",
    "LICENSE",
    "core/geometry_core.py",
    "config/*.yaml",
    "kb/*.yaml",
    "docs/T-000_protocolo_prerregistro.md",
    "patente_y_publicacion/*.md",
    "simulacion/em_core.py",
    "simulacion/piloto_nivel1.py",
    "simulacion/auditoria_piloto.py",
    "simulacion/generar_diagramas_t015.py",
    "simulacion/comparativa_configA_vs_B.py",
    "simulacion/generar_bloque2_campos_y_n2.py",
    "simulacion/sensibilidad_fase_mc.py",
    "cad_blender/scripts/render_campos3d_blender.py",
    "publication/scripts/regenerar_figuras_paper_en.py",
    "publication/scripts/compile_paper.py",
    "publication/scripts/build_release_package.py",
    "publication/scripts/upload_zenodo_sandbox.py",
    "engine/sync_crossref_ssot.py",
    "engine/build_summary_metrics.py",
    "tests/test_geometry_core.py",
    "tests/test_math_formulas.py",
    "audit/verify_citations.py",
    "audit/verify_sanity_limits.py",
    "audit/audit_consistency.py",
    "audit/generate_manifest.py",
    "audit/informe_adversarial_T030.md",
    "audit/ronda1_abogado_diablo.md",
    "audit/ronda2_abogado_diablo.md",
    "audit/ronda3_abogado_diablo.md",
    "audit/ronda4_abogado_diablo.md",
    "audit/diff_472d33b_7a9eeb9.patch",
    "simulacion/salidas/*.json",
    "simulacion/salidas/*.csv",
    "simulacion/salidas/*.md",
    "publication/README.md",
    "publication/summary_metrics.json",
    "publication/metrics_macros.tex",
    "publication/references.bib",
    "publication/paper_tetra_coil.tex",
    "publication/paper_tetra_coil.pdf",
    "publication/translations/*/*.tex",
    "publication/translations/*/*.pdf",
    "publication/resumen_ejecutivo_es.md",
    "publication/figures/*.pdf",
    "publication/figures/*.png",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(65536):
            h.update(chunk)
    return h.hexdigest()


def get_git_head(root: Path) -> str:
    try:
        out = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
        return out
    except Exception:
        return "unknown"


def get_pkg_versions() -> dict:
    vers = {"python": platform.python_version(), "platform": platform.platform()}
    for mod in ("numpy", "scipy", "magpylib", "matplotlib", "yaml"):
        try:
            m = __import__(mod)
            vers[mod] = getattr(m, "__version__", "installed")
        except Exception:
            vers[mod] = "not_installed"
    return vers


def collect_files(root: Path) -> list[Path]:
    found = set()
    for pat in GLOB_PATTERNS:
        for p in root.glob(pat):
            if p.is_file():
                found.add(p)
    return sorted(found, key=lambda p: p.relative_to(root).as_posix())


def generate_manifest(root: Path, out_path: Path) -> dict:
    files = collect_files(root)
    entries = {}
    for fp in files:
        rel = fp.relative_to(root).as_posix()
        entries[rel] = {
            "sha256": sha256_file(fp),
            "size_bytes": fp.stat().st_size,
        }
    manifest = {
        "manifest_version": "2.0-tetra-coil",
        "project": "Tetra-Coil-Research",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_head_at_generation": get_git_head(root),
        "environment": get_pkg_versions(),
        "total_files_hashed": len(entries),
        "files": entries,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Manifiesto SHA-256 generado en {out_path} ({len(entries)} archivos indexados).")
    return manifest


def verify_manifest(root: Path, manifest_path: Path) -> bool:
    if not manifest_path.exists():
        print(f"❌ No existe {manifest_path}")
        return False
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors = []
    for rel, info in data.get("files", {}).items():
        fp = root / rel
        if not fp.exists():
            errors.append(f"Archivo ausente: {rel}")
            continue
        actual = sha256_file(fp)
        if actual != info["sha256"]:
            errors.append(f"Hash SHA-256 modificado: {rel}")
    if errors:
        print("❌ FALLO DE INTEGRIDAD SHA-256:")
        for err in errors:
            print(f"   - {err}")
        return False
    print(f"✅ ÉXITO: 100% integridad SHA-256 verificada ({len(data['files'])} archivos intactos).")
    return True


def main():
    parser = argparse.ArgumentParser(description="Genera o verifica publication/manifest.json (SHA-256).")
    parser.add_argument("--verify", action="store_true", help="Verifica integridad contra manifest.json existente.")
    args = parser.parse_args()
    out_path = ROOT / "publication" / "manifest.json"
    if args.verify:
        sys.exit(0 if verify_manifest(ROOT, out_path) else 1)
    generate_manifest(ROOT, out_path)


if __name__ == "__main__":
    main()
