import datetime

def mezclar(api_evs, bg_evs, desde=0):
    eventos = []
    
    # Procesar eventos de la API
    for ev in api_evs:
        t = ev.get('t')
        if t is None:
            continue
        if isinstance(t, str):
            try:
                t_val = datetime.datetime.fromisoformat(t).timestamp()
            except (ValueError, TypeError):
                continue
        elif isinstance(t, (int, float)):
            t_val = t
        else:
            continue
        
        if t_val > desde:
            eventos.append({
                't': t_val,
                'datos': ev
            })
    
    # Procesar eventos de fondo
    for ev in bg_evs:
        t = ev.get('t')
        if t is None:
            continue
        if isinstance(t, str):
            try:
                t_val = datetime.datetime.fromisoformat(t).timestamp()
            except (ValueError, TypeError):
                continue
        elif isinstance(t, (int, float)):
            t_val = t
        else:
            continue
        
        if t_val > desde:
            datos = dict(ev)
            if 'fuente' not in datos:
                datos['fuente'] = 'fondo'
            eventos.append({
                't': t_val,
                'datos': datos
            })
    
    # Ordenar por t (más viejo primero)
    eventos.sort(key=lambda x: x['t'])
    
    return [ev['datos'] for ev in eventos]
