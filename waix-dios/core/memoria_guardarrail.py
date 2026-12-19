#!/usr/bin/env python3
"""Guardarraíl de memoria disponible para tareas del perfil de teléfono."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def memoria_disponible_mb(ruta: str | Path = "/proc/meminfo") -> int:
    contenido = Path(ruta).read_text(encoding="utf-8")
    coincidencia = re.search(r"^MemAvailable:\s+(\d+)\s+kB\s*$", contenido, re.MULTILINE)
    if not coincidencia:
        raise ValueError("No se encontró MemAvailable en /proc/meminfo.")
    return int(coincidencia.group(1)) // 1024


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Comprobar MemAvailable antes de una tarea pesada")
    parser.add_argument("--perfil", required=True, help="Ruta al JSON del perfil activo")
    parser.add_argument("--meminfo", default="/proc/meminfo", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    try:
        perfil = json.loads(Path(args.perfil).read_text(encoding="utf-8"))
        minimo_mb = int(perfil["limites"]["memoria_disponible_min_mb"])
        disponible_mb = memoria_disponible_mb(args.meminfo)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"[Waix Dios] AVISO: no se pudo verificar MemAvailable; tarea no iniciada: {exc}",
              file=sys.stderr)
        return 2

    if disponible_mb < minimo_mb:
        print(
            f"[Waix Dios] AVISO: solo hay {disponible_mb} MB disponibles; "
            f"el perfil requiere al menos {minimo_mb} MB. "
            "Se cancela esta tarea para proteger el dispositivo; no se termina ningún proceso.",
            file=sys.stderr,
        )
        return 1

    print(
        f"[Waix Dios] Memoria disponible: {disponible_mb} MB "
        f"(mínimo del perfil: {minimo_mb} MB). Guardarraíl OK."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
