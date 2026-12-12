import sys
import os
sys.path.append(os.path.expanduser("~/waix/modulos"))
from diccionario_etimologico import ruta_definicion

def responder(pregunta):
    resultado = ruta_definicion(pregunta)
    return resultado[0]
