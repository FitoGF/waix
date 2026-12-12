import json
import time

def anotar_nube(ruta, motivo: str, proveedor: str):
    if not motivo or not motivo.strip():
        raise ValueError("motivo vacío")
    registro = {"motivo": motivo, "proveedor": proveedor, "t": time.time()}
    with open(ruta, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
