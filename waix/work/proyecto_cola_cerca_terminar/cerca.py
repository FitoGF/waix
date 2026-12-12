import os

def guardar_archivo(texto):
    with open('salida.txt', 'w', encoding='utf-8') as _f:
        _f.write(texto)

def existe_archivo():
    return os.path.isfile('datos.txt')


from avance import fraccion

def esta_cerca(pasos, umbral=0.7):
    if not pasos and umbral > 0:
        return False
    return fraccion(pasos) >= umbral
