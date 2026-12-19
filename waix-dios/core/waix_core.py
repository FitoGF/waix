#!/usr/bin/env python3
"""Núcleo mínimo 100 % offline de Waix Dios (solo biblioteca estándar de Python 3)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

# Permitir importar módulos hermanos ejecutando desde cualquier directorio
_CORE_DIR = Path(__file__).resolve().parent
if str(_CORE_DIR) not in sys.path:
    sys.path.insert(0, str(_CORE_DIR))

from herramientas import ErrorRutaInsegura, HerramientasSeguras
from memoria import MemoriaLocal, asegurar_memoria


class WaixCore:
    """Ciclo mínimo: entender -> responder breve -> actuar con herramientas seguras -> registrar decisión."""

    def __init__(
        self,
        base_dir: Optional[str | Path] = None,
        data_dir: Optional[str | Path] = None,
    ) -> None:
        self.base_dir = Path(base_dir).resolve() if base_dir else _CORE_DIR.parent
        self.core_dir = self.base_dir / "core"
        if not self.core_dir.exists():
            self.core_dir = _CORE_DIR
        self.data_dir = Path(data_dir).resolve() if data_dir else (self.base_dir / "datos_locales")
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.identidad = self._cargar_identidad()
        self.perfil = self._cargar_perfil()
        self.memoria: MemoriaLocal = asegurar_memoria(self.data_dir)
        self.herramientas = HerramientasSeguras(
            raiz_trabajo=self.data_dir / "trabajo",
            archivo_decisiones=self.data_dir / "decisiones.jsonl",
        )

    def _cargar_identidad(self) -> str:
        ruta = self.core_dir / "identidad.txt"
        if ruta.exists():
            return ruta.read_text(encoding="utf-8").strip()
        return "Nombre: Waix (sin archivo de identidad)."

    def _cargar_perfil(self) -> Dict[str, Any]:
        candidatos = [self.base_dir / "perfil_activo.json"]
        carpeta_perfiles = self.base_dir / "profiles"
        if carpeta_perfiles.exists():
            candidatos.extend(sorted(carpeta_perfiles.glob("*.json")))
        for ruta in candidatos:
            if ruta.exists():
                try:
                    return json.loads(ruta.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    continue
        return {"id": "sin-perfil", "modo": {"offline_primero": True}}

    def entender(self, entrada: str) -> Dict[str, Any]:
        texto = (entrada or "").strip()
        if not texto:
            return {"intencion": "estado", "args": ""}
        partes = texto.split(None, 1)
        cmd = partes[0].lower()
        resto = partes[1].strip() if len(partes) > 1 else ""
        if cmd in ("estado", "status", "identidad"):
            return {"intencion": "estado", "args": resto}
        if cmd in ("recordar", "guardar", "memoria"):
            return {"intencion": "recordar", "args": resto}
        if cmd in ("buscar", "consultar"):
            return {"intencion": "buscar", "args": resto}
        if cmd == "escribir":
            return {"intencion": "escribir", "args": resto}
        if cmd == "leer":
            return {"intencion": "leer", "args": resto}
        if cmd == "deshacer":
            return {"intencion": "deshacer", "args": resto}
        return {"intencion": "conversar", "args": texto}

    def procesar(self, entrada: str) -> Dict[str, Any]:
        plan = self.entender(entrada)
        intencion = plan["intencion"]
        args = plan["args"]

        if intencion == "estado":
            perfil_id = self.perfil.get("id", "sin-perfil")
            total_mem = self.memoria.contar()
            resp = f"Waix activo en modo offline. Perfil: {perfil_id}. Registros en memoria local: {total_mem}."
            self.herramientas.registrar_decision("estado", perfil_id, "ok", resp)
            return {
                "ok": True,
                "intencion": intencion,
                "respuesta": resp,
                "perfil": perfil_id,
                "memoria_registros": total_mem,
                "offline": True,
            }

        if intencion == "recordar":
            if not args:
                return {"ok": False, "intencion": intencion, "respuesta": "Indique qué desea guardar en memoria."}
            item = self.memoria.agregar(args, tipo="nota")
            self.herramientas.registrar_decision("recordar", "memoria_local.jsonl", "ok", args[:80])
            return {
                "ok": True,
                "intencion": intencion,
                "respuesta": f"Guardado en memoria local ({self.memoria.contar()} registros).",
                "registro": item,
            }

        if intencion == "buscar":
            resultados = self.memoria.buscar(args)
            self.herramientas.registrar_decision("buscar", "memoria_local.jsonl", "ok", f"consulta={args[:60]}")
            return {
                "ok": True,
                "intencion": intencion,
                "respuesta": f"Se encontraron {len(resultados)} coincidencias en memoria local.",
                "resultados": resultados,
            }

        if intencion == "escribir":
            sub = args.split(None, 1)
            if len(sub) < 2:
                return {
                    "ok": False,
                    "intencion": intencion,
                    "respuesta": "Uso: escribir <ruta_relativa> <contenido>",
                }
            ruta_rel, contenido = sub[0], sub[1]
            try:
                res = self.herramientas.escribir_archivo(ruta_rel, contenido)
                return {
                    "ok": True,
                    "intencion": intencion,
                    "respuesta": f"Archivo {res['ruta']} guardado con respaldo reversible.",
                    "detalle": res,
                }
            except ErrorRutaInsegura as exc:
                self.herramientas.registrar_decision("escribir_bloqueado", ruta_rel, "bloqueado", str(exc))
                return {"ok": False, "intencion": intencion, "respuesta": f"Acción bloqueada: {exc}"}

        if intencion == "leer":
            if not args:
                return {"ok": False, "intencion": intencion, "respuesta": "Uso: leer <ruta_relativa>"}
            try:
                contenido = self.herramientas.leer_archivo(args)
                self.herramientas.registrar_decision("leer_archivo", args, "ok")
                return {"ok": True, "intencion": intencion, "respuesta": contenido}
            except (FileNotFoundError, ErrorRutaInsegura) as exc:
                return {"ok": False, "intencion": intencion, "respuesta": str(exc)}

        if intencion == "deshacer":
            if not args:
                return {"ok": False, "intencion": intencion, "respuesta": "Uso: deshacer <ruta_relativa>"}
            try:
                res = self.herramientas.deshacer(args)
                return {
                    "ok": bool(res["ok"]),
                    "intencion": intencion,
                    "respuesta": f"Resultado de deshacer sobre {args}: {res['accion']}.",
                    "detalle": res,
                }
            except ErrorRutaInsegura as exc:
                return {"ok": False, "intencion": intencion, "respuesta": f"Acción bloqueada: {exc}"}

        # Conversación breve 100 % offline
        resp = (
            f"Recibido en modo offline ({self.perfil.get('id', 'sin-perfil')}): "
            f"«{args[:120]}». Comandos: estado, recordar, buscar, escribir, leer, deshacer."
        )
        self.herramientas.registrar_decision("conversar", "cli", "ok", args[:80])
        return {"ok": True, "intencion": intencion, "respuesta": resp, "offline": True}


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Waix Dios — núcleo mínimo offline")
    parser.add_argument("--base-dir", default=None, help="Directorio base de la instalación de Waix")
    parser.add_argument("--data-dir", default=None, help="Directorio de memoria y datos privados locales")
    parser.add_argument("--json", action="store_true", dest="como_json", help="Imprimir salida en JSON")
    parser.add_argument("entrada", nargs="*", help="Comando o mensaje para Waix")
    args = parser.parse_args(argv)

    core = WaixCore(base_dir=args.base_dir, data_dir=args.data_dir)
    texto = " ".join(args.entrada).strip() or "estado"
    resultado = core.procesar(texto)

    if args.como_json:
        print(json.dumps(resultado, ensure_ascii=False))
    else:
        print(resultado["respuesta"])
    return 0 if resultado.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
