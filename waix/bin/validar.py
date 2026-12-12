def validar(lista):
    if not isinstance(lista, list) or not lista:
        return 'vacia'
    for i, b in enumerate(lista):
        if not isinstance(b, dict):
            return f'{i}: no dict'
        op = b.get('b')
        if op not in ('leer', 'buscar', 'reemplazar', 'insertar_despues', 'guardar'):
            return f'{i}: op'
        req = {'leer': ['ruta'], 'guardar': ['ruta'], 'buscar': ['texto'],
               'reemplazar': ['viejo', 'nuevo'], 'insertar_despues': ['ancla', 'texto']}
        for k in req[op]:
            if k not in b or not isinstance(b[k], str):
                return f'{i}: {k}'
    return ''
