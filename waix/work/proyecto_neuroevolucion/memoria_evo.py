import json
import os

def _leer(ruta):
    if not os.path.exists(ruta):
        return {}
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

def _escribir(ruta, data):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(data, f)

def cargar_mejor(ruta, clave):
    data = _leer(ruta)
    item = data.get(clave)
    if not item:
        return None
    return item.get("pesos")

def guardar_mejor(ruta, clave, pesos, puntaje):
    data = _leer(ruta)
    prev = data.get(clave)
    if prev is None or puntaje > prev.get("puntaje", float("-inf")):
        data[clave] = {"pesos": list(pesos), "puntaje": puntaje}
        _escribir(ruta, data)
