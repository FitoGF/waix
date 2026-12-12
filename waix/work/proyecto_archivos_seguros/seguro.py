import os

def leer(ruta):
    if not os.path.exists(ruta):
        return "NO_EXISTE"
    try:
        with open(ruta, 'r') as archivo:
            return archivo.read()
    except Exception:
        return "NO_EXISTE"

def contar_lineas(ruta):
    if not os.path.exists(ruta):
        return 0
    try:
        with open(ruta, 'r') as archivo:
            return sum(1 for _ in archivo)
    except Exception:
        return 0

def mem_libre_mb(texto):
    for linea in texto.splitlines():
        if linea.startswith("MemAvailable:"):
            partes = linea.split()
            if len(partes) >= 2:
                try:
                    kb = int(partes[1])
                    return kb // 1024
                except ValueError:
                    return 0
    return 0
