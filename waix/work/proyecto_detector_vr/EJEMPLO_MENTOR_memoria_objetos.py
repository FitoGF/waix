# Ejemplo mentor (COMPOSER). Firma exacta; similitud coseno.
import json, math, os

def _cos(a, b):
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x*y for x, y in zip(a, b))
    na = math.sqrt(sum(x*x for x in a)); nb = math.sqrt(sum(y*y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)

def guardar(nombre, rasgos, archivo):
    data = {}
    if os.path.exists(archivo):
        try:
            with open(archivo, "r", encoding="utf-8") as f:
                data = json.load(f) or {}
        except Exception:
            data = {}
    data[nombre] = list(rasgos)
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

def reconocer(rasgos, archivo, umbral=0.9):
    if not os.path.exists(archivo):
        return None
    with open(archivo, "r", encoding="utf-8") as f:
        data = json.load(f) or {}
    best_n, best_s = None, -1.0
    for nombre, vec in data.items():
        s = _cos(list(rasgos), list(vec))
        if s > best_s:
            best_n, best_s = nombre, s
    return best_n if best_s >= umbral else None
