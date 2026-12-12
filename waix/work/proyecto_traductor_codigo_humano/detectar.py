import re
import os

def guardar_archivo(texto):
    if not os.path.exists('salida.txt'):
        with open('salida.txt', 'w', encoding='utf-8') as _f:
            _f.write(texto)
    else:
        print("Archivo ya existente. No lo borro ni se creó salidas.txt")

def funcion():
    pass

def repetir_while():
    while False:
        pass


def tipo(texto):
    if not texto:
        return 'humano'
    marcas = ('def ', 'return ', 'import ', '=', '(', ')')
    if any(m in texto for m in marcas):
        return 'codigo'
    return 'humano'
