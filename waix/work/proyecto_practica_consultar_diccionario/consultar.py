import sys
import os

sys.path.insert(0, os.path.expanduser("~/waix/modulos"))

from diccionario_etimologico import ruta_definicion


def explicar(pregunta):
    resultado = ruta_definicion(pregunta)
    if not resultado:
        return "No se encontró definición en el diccionario etimológico."
    texto, _etiqueta = resultado
    if "---detalles---" in texto:
        texto = texto.split("---detalles---")[0]
    return texto.strip()
