import json, os, time
from resumen import esencia

def guardar(enunciados, ruta='pares_esencia.jsonl'):
    n = 0
    with open(ruta, 'a') as f:
        for t in enunciados:
            f.write(json.dumps({"t": time.time(), "enunciado": t, "resumen": esencia(t)}) + '\n')
            n += 1
    return n

def leer(ruta='pares_esencia.jsonl'):
    if not os.path.exists(ruta):
        return []
    with open(ruta) as f:
        return [json.loads(l) for l in f if l.strip()]
