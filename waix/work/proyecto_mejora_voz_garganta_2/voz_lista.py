from frases import separar_frases
from respira import insertar_pausas

def voz_lista(texto):
    frases = separar_frases(texto)
    if not frases:
        return False
    insertar_pausas(frases)
    return True
