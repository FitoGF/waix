def fraccion(pasos):
    if not pasos:
        return 0.0
    cantidad_ok = sum(1 for p in pasos if p.get('estado') == 'ok')
    total = len(pasos)
    return cantidad_ok / total
