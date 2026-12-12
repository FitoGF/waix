import json
import os

def hechos(ruta, n):
    registros = []
    with open(ruta, encoding='utf-8') as archivo:
        for linea in archivo:
            linea = linea.strip()
            if linea:
                registros.append(json.loads(linea))
    
    ultimos = registros[-n:]
    ultimos.reverse()
    
    return [{"tarea": r.get("tarea"), "ok": r.get("ok"), "area": r.get("area")} for r in ultimos]

def proximos(ruta_cola, n):
    registros = []
    with open(ruta_cola, encoding='utf-8') as archivo:
        for linea in archivo:
            linea = linea.strip()
            if linea:
                registros.append(json.loads(linea))
    
    proximos_registros = registros[:n]
    return [r.get("tarea") or r.get("desafio") for r in proximos_registros]

def tareas_proyectos(carpeta):
    pendientes = []
    en_curso = []
    hechas = []
    
    archivos = sorted([f for f in os.listdir(carpeta) if f.endswith('.json')])
    
    for archivo in archivos:
        ruta = os.path.join(carpeta, archivo)
        with open(ruta, encoding='utf-8') as f:
            proyecto = json.load(f)
        
        slug = proyecto.get('slug', '')
        estado_proyecto = proyecto.get('estado', '')
        pasos = proyecto.get('pasos', [])
        
        if estado_proyecto == 'activo':
            primer_pendiente = True
            for paso in pasos:
                tarea = paso.get('tarea', '')
                estado_paso = paso.get('estado', '')
                texto = f"{slug}: {tarea}"
                
                if estado_paso == 'ok':
                    hechas.append(texto)
                elif estado_paso == 'pendiente':
                    if primer_pendiente:
                        en_curso.append(texto)
                        primer_pendiente = False
                    else:
                        pendientes.append(texto)
        else:
            for paso in pasos:
                tarea = paso.get('tarea', '')
                texto = f"{slug}: {tarea}"
                hechas.append(texto)
    
    return {
        'pendientes': pendientes,
        'en_curso': en_curso,
        'hechas': hechas
    }


def tareas(carpeta, ruta_progreso, actual):
    import json
    from pathlib import Path

    # Leer progreso.json
    with open(ruta_progreso, 'r', encoding='utf-8') as f:
        progreso = json.load(f)

    # Obtener tareas de proyectos
    tareas_proy = tareas_proyectos(carpeta)
    pendientes = tareas_proy['pendientes']
    en_curso = tareas_proy['en_curso']
    hechas = tareas_proy['hechas']

    # Autodiagnósticos
    autodiag = progreso.get('autodiagnostico', {})
    for clave, valor in autodiag.items():
        if isinstance(valor, dict) and 'ok' in valor:
            texto = clave
            if valor['ok']:
                hechas.append(texto)
            else:
                pendientes.append(texto)

    # Maestría
    maestria = progreso.get('maestria_waixos', {})
    nivel = maestria.get('nivel', 1)
    en_curso.append(f'maestría WaixOS nivel {nivel}')

    # Actual (ejercicio o STEP actual) va PRIMERO en en_curso
    if actual:
        en_curso.insert(0, actual)

    return {
        'pendientes': pendientes,
        'en_curso': en_curso,
        'hechas': hechas
    }
