import re
import diccionario

STOP = {'the','and','for','not','has','with','from','error','line','file','name','object'}

def palabras(texto):
    texto = texto.lower()
    matches = re.findall(r'[a-z_]{3,}', texto)
    vistos = set()
    resultado = []
    for w in matches:
        if w in STOP:
            continue
        if w in vistos:
            continue
        vistos.add(w)
        resultado.append(w)
    return resultado

def consultar(texto, ruta=None, maximo=3):
    resultado = []
    vistos = set()
    for word in palabras(texto):
        if ruta is not None:
            lineas = diccionario.buscar(word, ruta=ruta)
        else:
            lineas = diccionario.buscar(word)
        for linea in lineas:
            if linea not in vistos:
                vistos.add(linea)
                resultado.append(linea)
                if len(resultado) >= maximo:
                    return resultado
    return resultado

def resumen(texto, ruta=None, limite=300):
    lineas = consultar(texto, ruta)
    resultado = []
    total_bytes = 0
    for linea in lineas:
        if not resultado:
            linea_bytes = len(linea.encode('utf-8'))
        else:
            linea_bytes = len(linea.encode('utf-8')) + 1
        if total_bytes + linea_bytes > limite:
            continue
        total_bytes += linea_bytes
        resultado.append(linea)
    return '\n'.join(resultado)
