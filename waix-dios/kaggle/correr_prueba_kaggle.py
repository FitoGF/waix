#!/usr/bin/env python3
"""Descarga Waix Dios verificado y ejecuta la prueba fija sin acceso a red."""

import argparse
import ctypes
import errno
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path, PurePosixPath

REPO = "https://github.com/FitoGF/waix.git"
RAW = "https://raw.githubusercontent.com/FitoGF/waix"
MARCADOR_CUADERNO = '\n\nif __name__ == "__main__":\n    raise SystemExit(main())\n'


def hardware():
    memoria = {}
    with open("/proc/meminfo", encoding="ascii") as archivo:
        for linea in archivo:
            partes = linea.split()
            if partes and partes[0] in ("MemTotal:", "MemAvailable:"):
                memoria[partes[0][:-1]] = int(partes[1]) * 1024
    if "MemTotal" not in memoria or "MemAvailable" not in memoria:
        raise RuntimeError("No se pudo determinar la RAM total y disponible")
    gpu = []
    try:
        resultado = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10, check=True,
        )
        gpu = [int(linea.strip()) * 1024 * 1024 for linea in resultado.stdout.splitlines()]
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return {
        "cpu_nucleos": os.cpu_count(),
        "ram_total_bytes": memoria["MemTotal"],
        "ram_disponible_bytes": memoria["MemAvailable"],
        "gpu_vram_bytes": gpu,
    }


def elegir_perfil(datos):
    if datos["ram_total_bytes"] >= 12 * 1024**3 and max(datos["gpu_vram_bytes"], default=0) >= 8 * 1024**3:
        return "pc-gpu", "GPU con al menos 8 GiB de VRAM y RAM total de al menos 12 GiB."
    return "nube", "No se cumplen ambos mínimos de pc-gpu; se usa el perfil de nube."


def descargar(url):
    with urllib.request.urlopen(url, timeout=60) as respuesta:
        return respuesta.read()


def revision_upstream():
    salida = subprocess.run(
        ["git", "ls-remote", REPO, "refs/heads/master"],
        capture_output=True, text=True, check=True, timeout=60,
        env={"PATH": os.defpath, "HOME": "/nonexistent", "GIT_CONFIG_NOSYSTEM": "1",
             "GIT_TERMINAL_PROMPT": "0"},
    ).stdout.strip().split()
    if len(salida) != 2 or salida[1] != "refs/heads/master" or not re.fullmatch(r"[0-9a-f]{40}", salida[0]):
        raise RuntimeError("No se pudo determinar el commit de FitoGF/waix")
    return salida[0]


def preparar(origen, destino, revision):
    def leer(ruta):
        if origen is not None:
            return (origen / ruta).read_bytes()
        return descargar(f"{RAW}/{revision}/waix-dios/{ruta}")

    manifiesto = json.loads(leer("manifest.json"))
    if manifiesto.get("repo") != "FitoGF/waix" or not re.fullmatch(
        r"[0-9A-Za-z][0-9A-Za-z._+-]{0,63}", manifiesto.get("version", "")
    ):
        raise ValueError("Repositorio o versión inválidos en manifest.json")
    entradas = manifiesto["core"] + list(manifiesto["perfiles"].values())
    vistos = set()
    for entrada in entradas:
        ruta = entrada["ruta"]
        partes = PurePosixPath(ruta)
        if (not isinstance(ruta, str) or partes.is_absolute() or
                len(partes.parts) != 2 or partes.parts[0] not in ("core", "profiles") or
                any(p in (".", "..") for p in ruta.split("/")) or
                partes.as_posix() != ruta or ruta in vistos):
            raise ValueError("Ruta inválida o duplicada en manifest.json")
        vistos.add(ruta)
        contenido = leer(ruta)
        if (not re.fullmatch(r"[0-9a-f]{64}", entrada["sha256"]) or
                hashlib.sha256(contenido).hexdigest() != entrada["sha256"] or
                len(contenido) != entrada["bytes"]):
            raise ValueError(f"SHA-256 o tamaño incorrecto para {ruta}")
        archivo = destino / ruta
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_bytes(contenido)
    necesarios = {"core/prueba_fija.py", "core/waix_core.py", "core/herramientas.py",
                  "core/memoria.py", "core/identidad.txt"}
    if not necesarios.issubset(vistos):
        raise ValueError("El manifiesto no incluye los archivos necesarios")
    for nombre in ("nube", "pc-gpu"):
        if manifiesto["perfiles"].get(nombre, {}).get("ruta") != f"profiles/{nombre}.json":
            raise ValueError("Falta un perfil requerido en el manifiesto")
    return manifiesto


def aislar_red():
    """Instala un filtro seccomp heredable que bloquea sockets e io_uring."""
    arquitecturas = {
        "x86_64": (0xC000003E, [41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 288, 299, 307, 425]),
        "aarch64": (0xC00000B7, [198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 212, 242, 243, 269, 425]),
    }
    if sys.platform != "linux" or platform.machine() not in arquitecturas:
        raise RuntimeError("El aislamiento requiere Linux x86_64 o aarch64 con seccomp")
    arquitectura, llamadas = arquitecturas[platform.machine()]

    class Filtro(ctypes.Structure):
        _fields_ = [("code", ctypes.c_ushort), ("jt", ctypes.c_ubyte),
                    ("jf", ctypes.c_ubyte), ("k", ctypes.c_uint)]

    class Programa(ctypes.Structure):
        _fields_ = [("len", ctypes.c_ushort), ("filter", ctypes.POINTER(Filtro))]

    # Verifica arquitectura y rechaza el ABI x32 antes de filtrar syscalls.
    instrucciones = [
        Filtro(0x20, 0, 0, 4), Filtro(0x15, 1, 0, arquitectura),
        Filtro(0x06, 0, 0, 0x80000000), Filtro(0x20, 0, 0, 0),
    ]
    if arquitectura == 0xC000003E:
        instrucciones += [Filtro(0x35, 0, 1, 0x40000000), Filtro(0x06, 0, 0, 0x80000000)]
    for llamada in llamadas:
        instrucciones += [Filtro(0x15, 0, 1, llamada), Filtro(0x06, 0, 0, 0x00050000 | errno.EPERM)]
    instrucciones.append(Filtro(0x06, 0, 0, 0x7FFF0000))
    arreglo = (Filtro * len(instrucciones))(*instrucciones)
    programa = Programa(len(instrucciones), arreglo)
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(38, 1, 0, 0, 0) != 0 or libc.prctl(22, 2, ctypes.byref(programa)) != 0:
        raise OSError(ctypes.get_errno(), "No se pudo activar seccomp")


def ejecutar_prueba(destino):
    inicio = time.perf_counter()
    proceso = subprocess.run(
        [sys.executable, "-B", str(destino / "core/prueba_fija.py"), "--json"],
        cwd=destino, capture_output=True, text=True, timeout=120, check=False,
        env={"PATH": os.defpath, "WAIX_OFFLINE": "1", "PYTHONDONTWRITEBYTECODE": "1"},
        close_fds=True, preexec_fn=aislar_red,
    )
    duracion = round((time.perf_counter() - inicio) * 1000, 2)
    if proceso.returncode != 0:
        raise RuntimeError("La prueba fija falló o no pudo ejecutarse aislada")
    datos = json.loads(proceso.stdout)
    if datos.get("ok") is not True or datos.get("aprobadas") != 10 or datos.get("total") != 10:
        raise RuntimeError("La prueba fija no produjo 10/10")
    for campo in ("latencia_ms", "ram_rss_pico_mb"):
        if type(datos.get(campo)) not in (int, float) or not 0 <= datos[campo] < 10**12:
            raise ValueError("Métrica inválida de la prueba fija")
    return {
        "aprobadas": 10, "total": 10, "latencia_ms": datos["latencia_ms"],
        "duracion_proceso_ms": duracion, "ram_rss_pico_mb": datos["ram_rss_pico_mb"],
        "aislamiento_red": "seccomp", "offline": True,
    }


def validar_cuaderno():
    carpeta = Path(__file__).resolve().parent
    codigo = (carpeta / "correr_prueba_kaggle.py").read_text(encoding="utf-8")
    if not codigo.endswith(MARCADOR_CUADERNO):
        raise ValueError("No se pudo validar la entrada del script")
    cuaderno = json.loads((carpeta / "waix_dios_kaggle.ipynb").read_text(encoding="utf-8"))
    celdas = [celda for celda in cuaderno["cells"] if celda["cell_type"] == "code"]
    if (cuaderno.get("nbformat") != 4 or len(celdas) != 1 or
            "".join(celdas[0]["source"]) != codigo.removesuffix(MARCADOR_CUADERNO) +
            '\n\nif main([]) != 0:\n    raise RuntimeError("Falló la prueba de Kaggle")\n'):
        raise ValueError("El cuaderno no coincide con el script")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modo-local", action="store_true", help="Usar el checkout local sin red")
    args = parser.parse_args(argv)
    reporte = Path.cwd() / "reporte_kaggle.json"
    reporte.unlink(missing_ok=True)
    try:
        if args.modo_local:
            validar_cuaderno()
            raiz = Path(__file__).resolve().parents[2]
            origen = raiz / "waix-dios"
            revision = subprocess.run(
                ["git", "-C", str(raiz), "rev-parse", "HEAD"], capture_output=True,
                text=True, check=True, timeout=10,
            ).stdout.strip()
            if not re.fullmatch(r"[0-9a-f]{40}", revision):
                raise ValueError("Commit local inválido")
        else:
            origen = None
            revision = revision_upstream()
        datos = hardware()
        perfil, motivo = elegir_perfil(datos)
        with tempfile.TemporaryDirectory(prefix="waix_kaggle_") as temporal:
            destino = Path(temporal)
            manifiesto = preparar(origen, destino, revision)
            (destino / "perfil_activo.json").write_bytes((destino / "profiles" / f"{perfil}.json").read_bytes())
            prueba = ejecutar_prueba(destino)
        resultado = {
            "hardware": datos, "perfil": perfil, "motivo_perfil": motivo,
            "version_manifiesto": manifiesto["version"], "commit": revision,
            "origen": "checkout_local" if args.modo_local else "FitoGF/waix",
            "prueba": prueba,
        }
        reporte.write_text(json.dumps(resultado, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        if json.loads(reporte.read_text(encoding="utf-8")) != resultado:
            raise ValueError("El reporte no pudo validarse")
        print("Prueba fija: 10/10. Reporte: reporte_kaggle.json")
        return 0
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
