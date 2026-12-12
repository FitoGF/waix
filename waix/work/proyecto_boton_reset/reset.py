def reset_estado(estado):
    estado['STEP'][0] = ''
    estado['COLMENA_JOBS'][0] = 0
    
    liberados = 0
    for trabajo in estado['trabajos']:
        if trabajo.get('estado') == 'corriendo':
            trabajo['estado'] = 'cancelado'
            liberados += 1
            
    return liberados
