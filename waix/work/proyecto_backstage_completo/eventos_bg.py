import json
import os
import time


def evento(tipo, texto, ruta='~/.waix/eventos_bg.jsonl'):
    ruta = os.path.expanduser(ruta)
    dir_name = os.path.dirname(ruta)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)
    linea = {"t": time.time(), "tipo": tipo, "texto": texto}
    with open(ruta, 'a', encoding='utf-8') as f:
        f.write(json.dumps(linea, ensure_ascii=False) + '\n')


def leer(ruta='~/.waix/eventos_bg.jsonl', desde=0):
    ruta = os.path.expanduser(ruta)
    resultado = []
    try:
        with open(ruta, 'r', encoding='utf-8') as f:
            for linea in f:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    dato = json.loads(linea)
                    if isinstance(dato, dict) and 't' in dato:
                        if dato['t'] > desde:
                            resultado.append(dato)
                except json.JSONDecodeError:
                    continue
    except Exception:
        pass
    return resultado
