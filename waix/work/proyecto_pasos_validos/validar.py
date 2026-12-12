def paso_ok(p):
    if not isinstance(p, dict):
        return False
    if 'tarea' not in p:
        return False
    tarea = p['tarea']
    if not isinstance(tarea, str):
        return False
    tarea_stripped = tarea.strip()
    if tarea_stripped == '' or tarea_stripped == '?':
        return False
    if 'archivo' not in p:
        return False
    return True

def limpiar(pasos):
    return [p for p in pasos if paso_ok(p)]
