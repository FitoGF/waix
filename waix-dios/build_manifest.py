#!/usr/bin/env python3
"""Genera manifest.json con versión, hashes SHA-256, tamaños y reglas de hardware."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
VERSION = "1.0.0"
REPO = "FitoGF/waix"
RAMA = "master"
BASE_RAW_URL = f"https://raw.githubusercontent.com/{REPO}/{RAMA}/waix-dios"


def sha256_archivo(ruta: Path) -> str:
    h = hashlib.sha256()
    with ruta.open("rb") as fh:
        for bloque in iter(lambda: fh.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()


def describir(ruta: Path) -> dict:
    rel = ruta.relative_to(BASE_DIR).as_posix()
    return {
        "ruta": rel,
        "sha256": sha256_archivo(ruta),
        "bytes": ruta.stat().st_size,
        "url": f"{BASE_RAW_URL}/{rel}",
    }


def main() -> int:
    core_files = sorted(
        p for p in (BASE_DIR / "core").iterdir()
        if p.is_file() and not p.name.startswith(".") and p.suffix != ".pyc"
    )
    profile_files = sorted(
        p for p in (BASE_DIR / "profiles").glob("*.json")
        if p.is_file()
    )

    perfiles = {}
    for pf in profile_files:
        perfiles[pf.stem] = describir(pf)

    manifiesto = {
        "nombre": "waix-dios",
        "version": VERSION,
        "repo": REPO,
        "rama": RAMA,
        "base_raw_url": BASE_RAW_URL,
        "reglas_hardware": [
            {"perfil": "telefono-6gb", "cuando": "os en [android, termux] o ram_gb <= 6"},
            {"perfil": "nube", "cuando": "os en [nube, cloud, server]"},
            {"perfil": "pc-gpu", "cuando": "gpu_gb >= 8 y ram_gb >= 12"},
            {"perfil": "pc-cpu", "cuando": "por defecto para PC sin GPU >= 8 GB"},
        ],
        "rollback": {
            "estrategia": "respaldo_bak_automatico",
            "preserva_memoria_local": True,
            "directorio_memoria_local": "datos_locales",
            "prueba_obligatoria": "core/prueba_fija.py",
        },
        "core": [describir(cf) for cf in core_files],
        "perfiles": perfiles,
    }

    salida = BASE_DIR / "manifest.json"
    salida.write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"manifest.json generado (v{VERSION}): {len(core_files)} archivos core, {len(perfiles)} perfiles.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
