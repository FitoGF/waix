import json
import os
from datetime import datetime


def pendientes(carpeta, ahora=None):
    """
    Lee los .json de la carpeta y devuelve la lista de slugs de proyectos
    con estado 'activo' que tengan al menos un paso 'pendiente' cuya
    pausa_hasta (si existe) ya pasó (ahora >= pausa_hasta).
    
    Orden: primero los urgentes (urgente True), después por prioridad menor,
    y a igualdad el más viejo (creado menor).
    """
    if ahora is None:
        ahora = datetime.now()
    
    slugs = []
    
    for filename in os.listdir(carpeta):
        if not filename.endswith('.json'):
            continue
        
        filepath = os.path.join(carpeta, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError):
            continue
        
        # Verificar que el proyecto esté activo
        if data.get('estado') != 'activo':
            continue
        
        # Verificar que tenga al menos un paso pendiente con pausa_hasta vencida
        pasos = data.get('pasos', [])
        tiene_pendiente_valido = False
        
        for paso in pasos:
            if paso.get('estado') != 'pendiente':
                continue
            
            pausa_hasta = paso.get('pausa_hasta')
            if pausa_hasta is not None:
                # Convertir a datetime si es string
                if isinstance(pausa_hasta, str):
                    try:
                        pausa_hasta = datetime.fromisoformat(pausa_hasta)
                    except ValueError:
                        continue
                
                if ahora < pausa_hasta:
                    continue
            
            tiene_pendiente_valido = True
            break
        
        if not tiene_pendiente_valido:
            continue
        
        # Extraer slug del nombre del archivo
        slug = os.path.splitext(filename)[0]
        
        # Extraer campos para ordenamiento
        urgente = data.get('urgente', False)
        prioridad_val = data.get('prioridad', 0)
        creado = data.get('creado', '')
        
        # Convertir creado a datetime si es string
        if isinstance(creado, str):
            try:
                creado_dt = datetime.fromisoformat(creado)
            except ValueError:
                creado_dt = datetime.min
        else:
            creado_dt = creado
        
        slugs.append({
            'slug': slug,
            'urgente': urgente,
            'prioridad': prioridad_val,
            'creado': creado_dt
        })
    
    # Ordenar: primero urgentes (True antes que False), luego prioridad menor, luego más viejo (creado menor)
    slugs.sort(key=lambda x: (
        not x['urgente'],
        x['prioridad'],
        x['creado']
    ))
    
    return [s['slug'] for s in slugs]


def elegir(carpeta, ahora, n_sesion):
    """
    Decide qué proyecto trabajar en esta sesión.
    
    Retorna tupla (slug, motivo)
    """
    pendientes_list = pendientes(carpeta, ahora)
    
    if not pendientes_list:
        return None, "no hay pendientes"
    
    # 1 de cada 4 sesiones: azar
    if n_sesion % 4 == 0:
        import random
        slug = random.choice(pendientes_list)
        return slug, "azar (1 de cada 4)"
    
    # Si hay pendientes, elegir el primero (ya ordenado)
    slug = pendientes_list[0]
    
    # Determinar motivo
    urgente = False
    for filename in os.listdir(carpeta):
        if not filename.endswith('.json'):
            continue
        filepath = os.path.join(carpeta, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError):
            continue
        slug_file = os.path.splitext(filename)[0]
        if slug_file == slug:
            urgente = data.get('urgente', False)
            break
    
    if urgente:
        motivo = "urgente"
    else:
        motivo = "pendiente más prioritario"
    
    return slug, motivo


def registrar(ev, eleccion):
    """
    Registra la elección en eventos.
    
    eleccion es la tupla (slug, motivo) que devuelve elegir().
    Llama ev('prioridad', f'elegí {slug}: {motivo}') y devuelve ese texto.
    """
    if eleccion is None:
        return None
    
    slug, motivo = eleccion
    texto = f"elegí {slug}: {motivo}"
    ev('prioridad', texto)
    return texto
