# -*- coding: utf-8 -*-
"""
publication/scripts/upload_zenodo_sandbox.py — Depósito de Prueba en Zenodo Sandbox (vía VPN).

Sube `publication/paper_tetra_coil.pdf` y `publication/release_v1.0.0_clean.zip`
con los metadatos de `.zenodo.json` a `https://sandbox.zenodo.org/api/deposit/depositions`
en modo BORRADOR (o publicado en Sandbox solo si se pasa `--publish-sandbox`).

NUNCA toca producción (`zenodo.org`). Requiere `ZENODO_SANDBOX_TOKEN` en entorno o en `.secret`.
"""

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PUB_DIR = ROOT / "publication"
SANDBOX_API = "https://sandbox.zenodo.org/api/deposit/depositions"
VPN_PROXY = os.environ.get("HTTP_PROXY", "http://127.0.0.1:8888")


def load_token() -> str:
    tok = os.environ.get("ZENODO_SANDBOX_TOKEN", "").strip()
    if tok:
        return tok
    sec = ROOT / ".secret"
    if sec.exists():
        for line in sec.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("ZENODO_SANDBOX_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError(
        "Falta ZENODO_SANDBOX_TOKEN. Genera un token de prueba en "
        "https://sandbox.zenodo.org/account/settings/applications/tokens/new/ "
        "(scopes: deposit:write, deposit:actions) y guárdalo en `.secret` (ignorado por Git) "
        "como ZENODO_SANDBOX_TOKEN=..."
    )


def make_opener():
    return urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": VPN_PROXY, "https": VPN_PROXY})
    )


def api_json(opener, url: str, token: str, method: str = "GET", payload=None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Authorization": f"Bearer {token}"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with opener.open(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def upload_file_to_bucket(opener, bucket_url: str, file_path: Path, token: str) -> dict:
    url = f"{bucket_url}/{file_path.name}"
    raw = file_path.read_bytes()
    req = urllib.request.Request(
        url,
        data=raw,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/octet-stream",
        },
        method="PUT",
    )
    with opener.open(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    p = argparse.ArgumentParser(description="Upload clean v1.0.0 staging package to Zenodo Sandbox")
    p.add_argument("--publish-sandbox", action="store_true", help="Publish record inside Zenodo Sandbox (not production)")
    args = p.parse_args()

    token = load_token()
    meta_path = ROOT / ".zenodo.json"
    pdf_path = PUB_DIR / "paper_tetra_coil.pdf"
    zip_path = PUB_DIR / "release_v1.0.0_clean.zip"
    for fp in (meta_path, pdf_path, zip_path):
        if not fp.exists():
            raise FileNotFoundError(f"Falta archivo obligatorio antes de subir: {fp}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    opener = make_opener()

    print(f"[Sandbox] Creando depósito borrador en {SANDBOX_API} vía {VPN_PROXY}...")
    dep = api_json(opener, SANDBOX_API, token, method="POST", payload={})
    dep_id = dep["id"]
    bucket_url = dep["links"]["bucket"]
    print(f"[Sandbox] Borrador creado: ID={dep_id} | HTML={dep['links'].get('html')}")

    for fp in (pdf_path, zip_path):
        print(f"[Sandbox] Subiendo {fp.name} ({fp.stat().st_size:,} bytes)...")
        upload_file_to_bucket(opener, bucket_url, fp, token)

    print("[Sandbox] Cargando metadatos desde .zenodo.json...")
    api_json(opener, f"{SANDBOX_API}/{dep_id}", token, method="PUT", payload={"metadata": meta})

    if args.publish_sandbox:
        pub = api_json(opener, f"{SANDBOX_API}/{dep_id}/actions/publish", token, method="POST", payload={})
        print(f"[Sandbox] ✅ Publicado en Zenodo SANDBOX: DOI={pub.get('doi')} | URL={pub['links'].get('record_html')}")
    else:
        print(f"[Sandbox] ✅ Borrador listo para revisión manual en: {dep['links'].get('html')}")


if __name__ == "__main__":
    main()
