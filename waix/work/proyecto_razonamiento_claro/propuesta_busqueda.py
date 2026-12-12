import re

def texto_busqueda(err, det, esperado, sintetico):
    if err.strip():
        return err
    m = re.search(r"salida\s*=\s*(['\"])(.*?)\1", det)
    if m:
        return sintetico(m.group(2), esperado)
    return det
