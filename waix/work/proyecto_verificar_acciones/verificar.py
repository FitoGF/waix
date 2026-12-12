import os
import py_compile
import json
import subprocess

def archivo(ruta, contiene=None):
    if not os.path.exists(ruta):
        return False, 'no existe'
    try:
        with open(ruta, 'r', encoding='utf-8') as f:
            contenido = f.read()
    except Exception:
        return False, 'error al leer'
    if not contenido:
        return False, 'vacio'
    if contiene is not None and contiene not in contenido:
        return False, 'falta el texto'
    return True, 'ok'

def compila(ruta):
    try:
        if ruta.endswith('.py'):
            py_compile.compile(ruta, doraise=True); return True, 'ok'
        if ruta.endswith('.json'):
            json.load(open(ruta, encoding='utf-8')); return True, 'ok'
        return archivo(ruta)
    except Exception as e:
        return False, str(e)[:200]

def comando(args, esperado='', timeout=20):
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        if r.returncode == 0 and (esperado == '' or esperado in (r.stdout or '')):
            return True, 'ok'
        return False, (r.stderr or r.stdout or 'fail')[:200]
    except Exception as e:
        return False, str(e)[:200]


def confirmar(accion, resultado, registro='~/.waix/verificaciones.jsonl'):
    import time as _t
    ok, motivo = resultado
    ruta = os.path.expanduser(registro)
    base = os.path.dirname(ruta)
    if base:
        os.makedirs(base, exist_ok=True)
    with open(ruta, 'a', encoding='utf-8') as f:
        f.write(json.dumps({"t": _t.time(), "accion": accion, "ok": bool(ok), "motivo": motivo}, ensure_ascii=False) + "\n")
    if ok:
        return "hecho: " + str(accion)
    return "NO verificado: " + str(accion) + " (" + str(motivo) + ")"
