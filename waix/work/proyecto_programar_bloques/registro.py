import json, time

def registrar(bloques, codigo, ok, ruta='pares.jsonl'):
    d = {"t": time.time(), "bloques": bloques, "codigo": codigo, "ok": bool(ok)}
    with open(ruta, 'a') as f:
        f.write(json.dumps(d) + '\n')

def leer_pares(ruta='pares.jsonl', solo_ok=True):
    try:
        with open(ruta) as f:
            pares = [json.loads(l) for l in f if l.strip()]
    except FileNotFoundError:
        return []
    return [d for d in pares if d['ok'] or not solo_ok]
