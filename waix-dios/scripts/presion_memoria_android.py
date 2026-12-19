#!/usr/bin/env python3
"""Reserva memoria en el emulador para una prueba Android controlada."""

from __future__ import annotations

import argparse
import ctypes
import json
import signal
import sys
import time
from pathlib import Path

CHUNK_MB = 8
POLL_SECONDS = 1


def memoria_disponible_mb() -> int:
    for linea in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        if linea.startswith("MemAvailable:"):
            return int(linea.split()[1]) // 1024
    raise RuntimeError("No se encontró MemAvailable en /proc/meminfo")


def guardar_estado(ruta: Path, estado: dict[str, object]) -> None:
    temporal = ruta.with_suffix(ruta.suffix + ".tmp")
    temporal.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")
    temporal.replace(ruta)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-mb", type=int, default=663)
    parser.add_argument("--floor-mb", type=int, default=576)
    parser.add_argument("--max-allocate-mb", type=int, default=3072)
    parser.add_argument("--max-hold-seconds", type=int, default=900)
    parser.add_argument("--state", required=True)
    parser.add_argument("--release-file", required=True)
    args = parser.parse_args()
    if args.target_mb <= args.floor_mb or args.floor_mb <= 0:
        parser.error("target-mb debe ser mayor que floor-mb, y floor-mb positivo")

    state_path = Path(args.state)
    release_path = Path(args.release_file)
    blocks: list[bytearray] = []
    block = None
    allocated_mb = 0
    before_mb = memoria_disponible_mb()
    state: dict[str, object] = {
        "status": "starting",
        "target_mb": args.target_mb,
        "floor_mb": args.floor_mb,
        "available_before_mb": before_mb,
    }

    def release_handler(_signum: int, _frame: object) -> None:
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, release_handler)
    try:
        if before_mb < args.floor_mb:
            raise RuntimeError(
                f"MemAvailable inicial {before_mb} MB, bajo el suelo seguro de {args.floor_mb} MB"
            )
        while memoria_disponible_mb() > args.target_mb:
            if release_path.exists():
                raise RuntimeError("se solicitó liberar memoria durante la reserva")
            disponible_mb = memoria_disponible_mb()
            remaining_mb = args.max_allocate_mb - allocated_mb
            if remaining_mb <= 0:
                raise RuntimeError("se alcanzó el límite de reserva sin llegar al objetivo")
            chunk_mb = min(CHUNK_MB, remaining_mb, max(1, disponible_mb - args.target_mb))
            block = bytearray(chunk_mb * 1024 * 1024)
            ctypes.memset(ctypes.addressof(ctypes.c_char.from_buffer(block)), 1, len(block))
            blocks.append(block)
            allocated_mb += chunk_mb
            disponible_mb = memoria_disponible_mb()
            if disponible_mb < args.floor_mb:
                raise RuntimeError(
                    f"MemAvailable cayó a {disponible_mb} MB, bajo el suelo seguro "
                    f"de {args.floor_mb} MB"
                )
            time.sleep(0.1)

        available_mb = memoria_disponible_mb()
        state.update({
            "status": "ready",
            "allocated_mb": allocated_mb,
            "available_at_target_mb": available_mb,
        })
        guardar_estado(state_path, state)
        deadline = time.monotonic() + args.max_hold_seconds
        while not release_path.exists() and time.monotonic() < deadline:
            time.sleep(POLL_SECONDS)
        if not release_path.exists():
            raise RuntimeError("se agotó el tiempo máximo de presión; se libera la memoria")
        return 0
    except (OSError, RuntimeError, KeyboardInterrupt) as exc:
        state.update({"status": "failed", "error": str(exc), "allocated_mb": allocated_mb})
        print(f"[presion_memoria_android] {exc}", file=sys.stderr)
        return 1
    finally:
        blocks.clear()
        block = None
        state["available_after_release_mb"] = memoria_disponible_mb()
        if state["status"] == "ready" and release_path.exists():
            state["status"] = "released"
        guardar_estado(state_path, state)


if __name__ == "__main__":
    raise SystemExit(main())
