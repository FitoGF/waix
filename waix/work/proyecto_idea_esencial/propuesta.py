from resumen import esencia

def antes_de_intento(tarea, contexto):
    tarea_esencia = esencia(tarea)
    contexto_esencia = esencia(contexto, 15)
    palabras_originales = len(tarea.split()) + len(contexto.split())
    palabras_nuevas = len(tarea_esencia.split()) + len(contexto_esencia.split())
    return {
        'tarea': tarea_esencia,
        'contexto': contexto_esencia,
        'ahorro': palabras_originales - palabras_nuevas
    }
