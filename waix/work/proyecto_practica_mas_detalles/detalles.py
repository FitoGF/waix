import sys
sys.path.append("/home/waix/modulos")
from diccionario_etimologico import ruta_definicion

def responder(pregunta):
    resultado = ruta_definicion(pregunta)
    if resultado:
        return resultado[0]
    return ""
