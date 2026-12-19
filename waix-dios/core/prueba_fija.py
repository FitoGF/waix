#!/usr/bin/env python3
"""Prueba fija local 100 % offline para validar cualquier clon o actualización de Waix Dios."""

from __future__ import annotations

import argparse
import json
import resource
import subprocess
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path
from typing import Callable, Dict, List, Tuple

_CORE_DIR = Path(__file__).resolve().parent
_BASE_DIR = _CORE_DIR.parent
if str(_CORE_DIR) not in sys.path:
    sys.path.insert(0, str(_CORE_DIR))

from herramientas import ErrorRutaInsegura, HerramientasSeguras
from memoria import asegurar_memoria
from waix_core import WaixCore


def _rss_mb() -> float:
    uso = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # En Linux ru_maxrss viene en KB; en macOS en bytes
    if sys.platform == "darwin":
        return round(uso / (1024 * 1024), 2)
    return round(uso / 1024.0, 2)


def ejecutar_pruebas() -> Dict[str, object]:
    inicio = time.perf_counter()
    tracemalloc.start()
    resultados: List[Dict[str, object]] = []

    def correr(nombre: str, fn: Callable[[], None]) -> None:
        t0 = time.perf_counter()
        try:
            fn()
            resultados.append({
                "nombre": nombre,
                "ok": True,
                "ms": round((time.perf_counter() - t0) * 1000, 2),
            })
        except Exception as exc:
            resultados.append({
                "nombre": nombre,
                "ok": False,
                "ms": round((time.perf_counter() - t0) * 1000, 2),
                "error": f"{type(exc).__name__}: {exc}",
            })

    with tempfile.TemporaryDirectory(prefix="waix_prueba_fija_") as tmp:
        tmp_path = Path(tmp)

        def t_identidad() -> None:
            ruta = _CORE_DIR / "identidad.txt"
            assert ruta.exists(), "Falta core/identidad.txt"
            contenido = ruta.read_text(encoding="utf-8")
            assert "Waix" in contenido and len(contenido.strip()) >= 40, "Identidad inválida o muy corta"

        def t_perfil() -> None:
            candidatos = [_BASE_DIR / "perfil_activo.json"]
            if (_BASE_DIR / "profiles").exists():
                candidatos.extend(sorted((_BASE_DIR / "profiles").glob("*.json")))
            encontrado = None
            for p in candidatos:
                if p.exists():
                    encontrado = json.loads(p.read_text(encoding="utf-8"))
                    break
            assert encontrado is not None, "No se encontró perfil JSON"
            for clave in ("id", "hardware", "modelos", "limites"):
                assert clave in encontrado, f"Falta clave '{clave}' en perfil"

        def t_memoria_rw() -> None:
            mem = asegurar_memoria(tmp_path / "mem1")
            mem.agregar("Waix funciona sin internet", tipo="principio", etiquetas=["offline"])
            mem.agregar("Respaldar antes de editar", tipo="regla", etiquetas=["seguridad"])
            items = mem.leer()
            assert len(items) == 2, f"Esperados 2 registros, hubo {len(items)}"
            assert items[0]["texto"] == "Waix funciona sin internet"

        def t_memoria_buscar() -> None:
            mem = asegurar_memoria(tmp_path / "mem1")
            hits = mem.buscar("seguridad")
            assert len(hits) == 1 and "Respaldar" in hits[0]["texto"], "Búsqueda en memoria falló"
            vacio = mem.buscar("termino_inexistente_xyz")
            assert len(vacio) == 0, "Búsqueda devolvió falsos positivos"

        def t_memoria_preserva() -> None:
            mem_dir = tmp_path / "mem1"
            antes = asegurar_memoria(mem_dir).contar()
            despues = asegurar_memoria(mem_dir).contar()
            assert antes == despues == 2, "asegurar_memoria sobrescribió datos previos"

        def t_herramientas_bak() -> None:
            h = HerramientasSeguras(tmp_path / "work", tmp_path / "decisiones.jsonl")
            r1 = h.escribir_archivo("nota.txt", "version 1")
            assert r1["ok"] and r1["creado_nuevo"] is True
            r2 = h.escribir_archivo("nota.txt", "version 2")
            assert r2["ok"] and r2["creado_nuevo"] is False
            assert h.leer_archivo("nota.txt") == "version 2"
            bak = (tmp_path / "work" / "nota.txt.bak")
            assert bak.exists() and bak.read_text(encoding="utf-8") == "version 1", "Respaldo .bak incorrecto"
            assert len(h.listar_decisiones()) >= 2, "No se registraron decisiones"

        def t_herramientas_deshacer() -> None:
            h = HerramientasSeguras(tmp_path / "work", tmp_path / "decisiones.jsonl")
            res = h.deshacer("nota.txt")
            assert res["ok"] and res["accion"] == "restaurado_desde_bak"
            assert h.leer_archivo("nota.txt") == "version 1", "deshacer() no restauró el contenido original"

        def t_herramientas_bloquea_escape() -> None:
            h = HerramientasSeguras(tmp_path / "work", tmp_path / "decisiones.jsonl")
            bloqueado = False
            try:
                h.escribir_archivo("../fuera.txt", "no permitido")
            except ErrorRutaInsegura:
                bloqueado = True
            assert bloqueado, "No se bloqueó escritura fuera del directorio seguro"

        def t_ciclo_core() -> None:
            core = WaixCore(base_dir=_BASE_DIR, data_dir=tmp_path / "core_data")
            r_est = core.procesar("estado")
            assert r_est["ok"] and r_est["offline"] is True
            r_rec = core.procesar("recordar Prueba fija de ciclo completo")
            assert r_rec["ok"]
            r_bus = core.procesar("buscar ciclo completo")
            assert r_bus["ok"] and len(r_bus["resultados"]) == 1
            r_esc = core.procesar("escribir borrador.txt Hola Waix")
            assert r_esc["ok"]
            r_esc2 = core.procesar("escribir borrador.txt Hola Waix v2")
            assert r_esc2["ok"]
            r_des = core.procesar("deshacer borrador.txt")
            assert r_des["ok"]
            r_lee = core.procesar("leer borrador.txt")
            assert r_lee["ok"] and r_lee["respuesta"] == "Hola Waix"

        def t_cli_subprocess() -> None:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(_CORE_DIR / "waix_core.py"),
                    "--base-dir",
                    str(_BASE_DIR),
                    "--data-dir",
                    str(tmp_path / "cli_data"),
                    "--json",
                    "estado",
                ],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            assert proc.returncode == 0, f"CLI falló ({proc.returncode}): {proc.stderr}"
            data = json.loads(proc.stdout)
            assert data.get("ok") is True and data.get("offline") is True

        pruebas: List[Tuple[str, Callable[[], None]]] = [
            ("identidad_presente", t_identidad),
            ("perfil_valido", t_perfil),
            ("memoria_escribir_leer", t_memoria_rw),
            ("memoria_buscar", t_memoria_buscar),
            ("memoria_no_sobrescribe", t_memoria_preserva),
            ("herramienta_escribir_y_bak", t_herramientas_bak),
            ("herramienta_deshacer", t_herramientas_deshacer),
            ("herramienta_bloquea_escape", t_herramientas_bloquea_escape),
            ("ciclo_core_offline", t_ciclo_core),
            ("cli_subprocess_offline", t_cli_subprocess),
        ]
        for nombre, fn in pruebas:
            correr(nombre, fn)

    _, pico_py_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)
    aprobadas = sum(1 for r in resultados if r["ok"])
    total = len(resultados)

    return {
        "ok": aprobadas == total,
        "aprobadas": aprobadas,
        "total": total,
        "latencia_ms": latencia_ms,
        "ram_pico_python_mb": round(pico_py_bytes / (1024 * 1024), 3),
        "ram_rss_pico_mb": _rss_mb(),
        "pruebas": resultados,
    }


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prueba fija offline de Waix Dios")
    parser.add_argument("--json", action="store_true", dest="como_json", help="Imprimir reporte JSON")
    args = parser.parse_args(argv)

    reporte = ejecutar_pruebas()
    if args.como_json:
        print(json.dumps(reporte, ensure_ascii=False, indent=2))
    else:
        print(
            f"Prueba fija Waix Dios: {reporte['aprobadas']}/{reporte['total']} "
            f"| latencia: {reporte['latencia_ms']} ms "
            f"| RAM pico RSS: {reporte['ram_rss_pico_mb']} MB "
            f"(Python: {reporte['ram_pico_python_mb']} MB)"
        )
        for item in reporte["pruebas"]:
            marca = "OK" if item["ok"] else "FALLO"
            extra = f" — {item['error']}" if not item["ok"] else ""
            print(f"  [{marca}] {item['nombre']} ({item['ms']} ms){extra}")
    return 0 if reporte["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
