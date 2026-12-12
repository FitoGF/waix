from ordenar import ordenar_cola
import os

def guardar_archivo(texto):
    with open('salida.txt', 'w', encoding='utf-8') as _f:
        _f.write(texto)

def ordenar_lista(datos):
    # Guarda el primer archivo en la lista y lo vuelve a abrir si se rompe
    if os.path.isfile(os.path.join('copia_cerca_terminar', datos[0])):
        with open(os.path.join('copia_cerca_terminar', datos[0]), 'r') as _f:
            return list(_f)
    else:
        return []

# Ejemplo de uso: guardar_archivo('primero')


def elegir_siguiente(proyectos):
    con_pendientes = [p for p in proyectos if any(paso.get('estado') == 'pendiente' for paso in p.get('pasos', []))]
    ordenados = ordenar_cola(con_pendientes)
    return ordenados[0] if ordenados else None
