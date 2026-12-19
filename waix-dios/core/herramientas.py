#!/usr/bin/env python3
"""Herramientas seguras y reversibles para Waix con respaldo .bak y bitácora de decisiones."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


def _ahora_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ErrorRutaInsegura(ValueError):
    """Se lanza cuando una ruta intenta salir del directorio permitido."""


class HerramientasSeguras:
    """Operaciones de archivo controladas, con respaldo .bak, deshacer() y registro JSONL."""

    def __init__(self, raiz_trabajo: str | Path, archivo_decisiones: str | Path) -> None:
        self.raiz = Path(raiz_trabajo).resolve()
        self.raiz.mkdir(parents=True, exist_ok=True)
        self.archivo_decisiones = Path(archivo_decisiones).resolve()
        self.archivo_decisiones.parent.mkdir(parents=True, exist_ok=True)

    def _resolver_seguro(self, ruta_rel: str | Path) -> Path:
        candidata = (self.raiz / Path(ruta_rel)).resolve()
        try:
            candidata.relative_to(self.raiz)
        except ValueError as exc:
            raise ErrorRutaInsegura(f"Ruta fuera de la zona segura: {ruta_rel}") from exc
        return candidata

    def registrar_decision(
        self,
        accion: str,
        objetivo: str,
        resultado: str,
        detalle: str = "",
        respaldo: Optional[str] = None,
    ) -> Dict[str, Any]:
        registro: Dict[str, Any] = {
            "ts": _ahora_iso(),
            "accion": accion,
            "objetivo": objetivo,
            "resultado": resultado,
            "detalle": detalle,
        }
        if respaldo:
            registro["respaldo"] = respaldo
        with self.archivo_decisiones.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(registro, ensure_ascii=False) + "\n")
        return registro

    def listar_decisiones(self, limite: int = 50) -> List[Dict[str, Any]]:
        if not self.archivo_decisiones.exists():
            return []
        salida: List[Dict[str, Any]] = []
        with self.archivo_decisiones.open("r", encoding="utf-8") as fh:
            for linea in fh:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    salida.append(json.loads(linea))
                except json.JSONDecodeError:
                    continue
        return salida[-limite:] if limite > 0 else salida

    def leer_archivo(self, ruta_rel: str) -> str:
        destino = self._resolver_seguro(ruta_rel)
        if not destino.exists():
            raise FileNotFoundError(f"No existe el archivo: {ruta_rel}")
        return destino.read_text(encoding="utf-8")

    def escribir_archivo(self, ruta_rel: str, contenido: str) -> Dict[str, Any]:
        destino = self._resolver_seguro(ruta_rel)
        destino.parent.mkdir(parents=True, exist_ok=True)
        ruta_bak = Path(str(destino) + ".bak")
        marca_nuevo = Path(str(destino) + ".nuevo.bak")

        creado_nuevo = not destino.exists()
        respaldo_usado: Optional[str] = None

        if destino.exists():
            shutil.copy2(destino, ruta_bak)
            respaldo_usado = str(ruta_bak.relative_to(self.raiz))
            if marca_nuevo.exists():
                marca_nuevo.unlink()
        else:
            marca_nuevo.write_text("creado_nuevo\n", encoding="utf-8")
            respaldo_usado = str(marca_nuevo.relative_to(self.raiz))

        fd, tmp_path = tempfile.mkstemp(dir=str(destino.parent), prefix=".tmp_waix_")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(contenido)
            os.replace(tmp_path, destino)
        except Exception:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

        self.registrar_decision(
            accion="escribir_archivo",
            objetivo=str(destino.relative_to(self.raiz)),
            resultado="ok",
            detalle="creado_nuevo" if creado_nuevo else "actualizado_con_bak",
            respaldo=respaldo_usado,
        )
        return {
            "ok": True,
            "ruta": str(destino.relative_to(self.raiz)),
            "respaldo": respaldo_usado,
            "creado_nuevo": creado_nuevo,
        }

    def deshacer(self, ruta_rel: str) -> Dict[str, Any]:
        destino = self._resolver_seguro(ruta_rel)
        ruta_bak = Path(str(destino) + ".bak")
        marca_nuevo = Path(str(destino) + ".nuevo.bak")

        if ruta_bak.exists():
            shutil.copy2(ruta_bak, destino)
            ruta_bak.unlink()
            self.registrar_decision(
                accion="deshacer",
                objetivo=str(destino.relative_to(self.raiz)),
                resultado="ok",
                detalle="restaurado_desde_bak",
            )
            return {
                "ok": True,
                "accion": "restaurado_desde_bak",
                "ruta": str(destino.relative_to(self.raiz)),
            }

        if marca_nuevo.exists():
            if destino.exists():
                destino.unlink()
            marca_nuevo.unlink()
            self.registrar_decision(
                accion="deshacer",
                objetivo=str(destino.relative_to(self.raiz)),
                resultado="ok",
                detalle="eliminado_archivo_nuevo",
            )
            return {
                "ok": True,
                "accion": "eliminado_archivo_nuevo",
                "ruta": str(destino.relative_to(self.raiz)),
            }

        self.registrar_decision(
            accion="deshacer",
            objetivo=str(destino.relative_to(self.raiz)),
            resultado="sin_respaldo",
            detalle="no_hay_bak_disponible",
        )
        return {
            "ok": False,
            "accion": "sin_respaldo",
            "ruta": str(destino.relative_to(self.raiz)),
        }
