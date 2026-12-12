import json
import os
import time
import re

_OMIT = {"t": 0.0, "msg": ""}

def _acortar(tipo, texto):
    texto = str(texto or "")
    if tipo == "omitido" or "omitido" in texto:
        return texto[:160]
    if str(tipo or "").startswith("proyecto"):
        m = re.search(r"Proyecto (\S+) paso (\d+/\d+):", texto)
        okbit = "ok=True" if "ok=True" in texto else ("ok=False" if "ok=False" in texto else "")
        err = ""
        for key in ("error=", "salida="):
            if key in texto:
                err = texto[texto.find(key):texto.find(key) + 100]
                break
        if m:
            return f"reposo proyecto {m.group(1)} {m.group(2)} {okbit} {err}".strip()[:180]
        return texto[:180]
    return texto[:220]

def evento(tipo, texto, ruta='~/.waix/eventos_bg.jsonl'):
    texto = _acortar(tipo, texto)
    if tipo == "omitido" or "omitido" in str(texto):
        nowt = time.time()
        gap = 600 if texto == _OMIT.get("msg") else 180
        if nowt - float(_OMIT.get("t") or 0) < gap:
            return
        _OMIT.update(t=nowt, msg=texto)
    ruta = os.path.expanduser(ruta)
    dir_name = os.path.dirname(ruta)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)
    linea = {"t": time.time(), "tipo": tipo, "texto": texto}
    with open(ruta, 'a', encoding='utf-8') as f:
        f.write(json.dumps(linea, ensure_ascii=False) + '\n')
    try:
        _espejo_api(tipo, texto)
    except Exception:
        pass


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


def _espejo_api(tipo, texto, t=None):
    """14/11 merge: también escribe en events.jsonl para el Backstage (id monotónico)."""
    try:
        evf = os.path.expanduser("~/.waix/events.jsonl")
        t = time.time() if t is None else t
        last_id = 0
        try:
            lines = open(evf, encoding="utf-8").read().splitlines()[-5:]
            for l in lines:
                try: last_id = max(last_id, int(json.loads(l).get("id") or 0))
                except Exception: pass
        except Exception:
            pass
        rec = {"id": last_id + 1, "ts": round(t, 3), "kind": tipo, "msg": str(texto)[:220], "fuente": "fondo"}
        open(evf, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass
