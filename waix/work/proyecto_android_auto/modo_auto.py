def respuesta_corta(texto, max_palabras=15):
    if not texto:
        return ''
    # Buscar el primer punto, ! o ?
    for i, c in enumerate(texto):
        if c in '.!?':
            texto = texto[:i+1]
            break
    palabras = texto.split()
    return ' '.join(palabras[:max_palabras])
