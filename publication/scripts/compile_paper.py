# -*- coding: utf-8 -*-
"""
publication/scripts/compile_paper.py — Compilador Reproducible con Tectonic (Docker + VPN).

Compila un manuscrito LaTeX en `publication/` usando la imagen Docker
`investigador-autonomo:latest` (Tectonic 0.17.0), enrutado por `vpn_proton`
y guardando la caché del bundle en `publication/.tectonic_cache` (nunca en `$HOME`).
"""
import argparse
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
PUB_DIR = ROOT / "publication"


def compile_latex_to_pdf(tex_file: Path, keep_logs: bool = True) -> Path:
    tex_file = tex_file.resolve()
    if not tex_file.exists():
        raise FileNotFoundError(f"Archivo LaTeX no encontrado: {tex_file}")

    try:
        rel_tex = tex_file.relative_to(PUB_DIR.resolve())
        mount_dir = PUB_DIR.resolve()
        tex_arg = rel_tex.as_posix()
    except ValueError:
        mount_dir = tex_file.parent
        tex_arg = tex_file.name

    cache_dir = mount_dir / ".tectonic_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    # Detectar si vpn_proton está activo para enrutar descargas de bundle por VPN
    vpn_check = subprocess.run(
        ["docker", "ps", "--filter", "name=^/vpn_proton$", "--format", "{{.Names}}"],
        capture_output=True, text=True
    )
    net_args = ["--network", "container:vpn_proton"] if "vpn_proton" in vpn_check.stdout else []

    tectonic_args = ["tectonic", "-X", "compile"]
    if keep_logs:
        tectonic_args.append("--keep-logs")
    tectonic_args.append(tex_arg)

    cmd = [
        "docker", "run", "--rm",
        *net_args,
        "-u", f"{subprocess.check_output(['id', '-u'], text=True).strip()}:{subprocess.check_output(['id', '-g'], text=True).strip()}",
        "-e", "XDG_CACHE_HOME=/work/.tectonic_cache",
        "-e", "HOME=/work/.tectonic_cache",
        "-v", f"{mount_dir}:/work",
        "-w", "/work",
        "investigador-autonomo:latest",
        *tectonic_args,
    ]
    print(f"[Compiler] Ejecutando Tectonic en Docker: {' '.join(tectonic_args)}")
    res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if res.stdout.strip():
        print(res.stdout)
    if res.returncode != 0:
        print(res.stderr, file=sys.stderr)
        raise RuntimeError(f"Error compilando {tex_file.name} (exit {res.returncode})")

    pdf_out = tex_file.parent / f"{tex_file.stem}.pdf"
    if not pdf_out.exists():
        raise RuntimeError(f"Compilación terminó con código 0 pero no se encontró {pdf_out}")
    print(f"[Compiler] ✅ PDF compilado exitosamente: {pdf_out} ({pdf_out.stat().st_size:,} bytes)")
    return pdf_out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compile Tetra-Coil-Research paper via Tectonic Docker")
    parser.add_argument("--tex", default=str(PUB_DIR / "paper_tetra_coil.tex"), help="Path to .tex file")
    args = parser.parse_args()
    compile_latex_to_pdf(Path(args.tex))
