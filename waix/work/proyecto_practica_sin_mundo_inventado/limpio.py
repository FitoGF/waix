import sys
import os

sys.path.append(os.path.expanduser("~/waix/modulos"))
from diccionario_etimologico import ruta_definicion

def responder(pregunta):
    resultado = ruta_definicion(pregunta)
    if resultado:
        return resultado[0]
    return "no se puede verificar sin el diccionario."
