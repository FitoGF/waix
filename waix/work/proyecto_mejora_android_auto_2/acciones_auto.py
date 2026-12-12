from prioridad import ordenar_comandos
def acciones_segura():
    return ["copia", "deshacer", "revertir"]


def acciones_seguras():  # Returns a list of strings that are valid and do not cause distractions.
    return [c for c in open('acciones_auto.py').read().splitlines() if len(c) >= 3]
