import json
import os

def anotar_pista(ruta, pista, sirvio: bool):
    linea = json.dumps({'pista': pista, 'sirvio': sirvio}, ensure_ascii=False)
    with open(ruta, 'a', encoding='utf-8') as f:
        f.write(linea + '\n')


def tasa_sirvio(ruta):
    if not os.path.exists(ruta):
        return 0.0
    total = 0
    sirvio = 0
    with open(ruta, 'r', encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            try:
                obj = json.loads(linea)
            except json.JSONDecodeError:
                continue
            total += 1
            if obj.get('sirvio') is True:
                sirvio += 1
    if total == 0:
        return 0.0
    return round(sirvio / total, 2)
