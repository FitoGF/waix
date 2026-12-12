def puntuar_zona(viajes, zona):
    """Calcula el promedio de por_hora para una zona dada."""
    viajes_zona = [v for v in viajes if v.get('zona') == zona]
    
    if not viajes_zona:
        return 0.0
    
    total = sum(v.get('por_hora', 0) for v in viajes_zona)
    return total / len(viajes_zona)
