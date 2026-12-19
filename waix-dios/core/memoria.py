#!/usr/bin/env python3
"""Memoria local privada de Waix en formato JSONL legible y editable."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


def _ahora_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class MemoriaLocal:
    """Almacén local append-only en JSONL que las actualizaciones nunca sobrescriben."""

    def __init__(self, ruta_archivo: str | Path) -> None:
        self.ruta = Path(ruta_archivo)

    def asegurar(self) -> Path:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        if not self.ruta.exists():
            self.ruta.touch()
        return self.ruta

    def agregar(
        self,
        texto: str,
        tipo: str = "nota",
        etiquetas: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        texto_limpio = (texto or "").strip()
        if not texto_limpio:
            raise ValueError("El texto de memoria no puede estar vacío.")
        self.asegurar()
        entrada: Dict[str, Any] = {
            "ts": _ahora_iso(),
            "tipo": tipo,
            "texto": texto_limpio,
            "etiquetas": list(etiquetas or []),
        }
        with self.ruta.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entrada, ensure_ascii=False) + "\n")
        return entrada

    def leer(self, limite: Optional[int] = None) -> List[Dict[str, Any]]:
        if not self.ruta.exists():
            return []
        registros: List[Dict[str, Any]] = []
        with self.ruta.open("r", encoding="utf-8") as fh:
            for linea in fh:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    item = json.loads(linea)
                    if isinstance(item, dict):
                        registros.append(item)
                except json.JSONDecodeError:
                    continue
        if limite is not None and limite >= 0:
            return registros[-limite:] if limite > 0 else []
        return registros

    def buscar(self, consulta: str, limite: int = 20) -> List[Dict[str, Any]]:
        q = (consulta or "").strip().lower()
        if not q:
            return self.leer(limite=limite)
        coincidencias: List[Dict[str, Any]] = []
        for item in self.leer():
            texto = str(item.get("texto", "")).lower()
            tipo = str(item.get("tipo", "")).lower()
            etiquetas = " ".join(str(e).lower() for e in item.get("etiquetas", []))
            if q in texto or q in tipo or q in etiquetas:
                coincidencias.append(item)
        return coincidencias[-limite:] if limite > 0 else coincidencias

    def contar(self) -> int:
        return len(self.leer())


def asegurar_memoria(directorio_datos: str | Path) -> MemoriaLocal:
    """Devuelve una instancia de MemoriaLocal sin sobrescribir datos previos."""
    mem = MemoriaLocal(Path(directorio_datos) / "memoria_local.jsonl")
    mem.asegurar()
    return mem
