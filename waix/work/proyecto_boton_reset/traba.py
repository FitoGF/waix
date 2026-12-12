def trabado(historial, ahora, n, llama_activa):
    """
    historial: lista de tuplas (t, step) donde t es timestamp (float) y step es str.
    ahora: timestamp actual (float).
    n: umbral en segundos (int/float).
    llama_activa: bool.
    Devuelve True si el último step no está vacío, lleva igual más de n segundos y llama_activa es False.
    """
    if llama_activa:
        return False
    if not historial:
        return False
    
    ultimo_step = historial[-1][1]
    if not ultimo_step:
        return False
    
    # Buscar el timestamp del último cambio de step
    t_ultimo_cambio = historial[-1][0]
    for t, step in reversed(historial[:-1]):
        if step != ultimo_step:
            break
        t_ultimo_cambio = t
    
    return (ahora - t_ultimo_cambio) > n
