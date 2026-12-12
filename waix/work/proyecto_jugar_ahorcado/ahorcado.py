import re
import os

def parsear(patron):
    return patron.lower().split()

def coincide(patron, palabra):
    slots = parsear(patron)
    palabra = palabra.lower()
    
    if len(slots) != len(palabra):
        return False

    for p, c in zip(slots, palabra):
        if p != '_' and p != c:
            return False
    
    return True

def candidatos(rutas):
    nombres = set()
    for ruta in rutas:
        if not os.path.exists(ruta):
            continue
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                text = f.read()
            nombres.update(re.findall(r'def (\w+)', text))
        except Exception:
            continue
    return sorted(nombres)


def filtrar(patron, palabras):
    return [palabra for palabra in palabras if coincide(patron, palabra)]

def usar_pista(texto, rutas):
    match = re.search(r'(?<![A-Za-z0-9_])((?:[A-Za-z0-9_](?: [A-Za-z0-9_]){1,}))(?![A-Za-z0-9_])', texto)
    if not match:
        return []
    board = match.group(1)
    return filtrar(board, candidatos(rutas))
