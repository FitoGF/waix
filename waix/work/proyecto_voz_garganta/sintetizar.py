from garganta import fonema_a_params, texto_a_fonemas, nombres_especiales

def sintetizar(texto, idioma="es"):
    """Devuelve secuencia de parámetros articulatorios por fonema."""
    fonemas = texto_a_fonemas(texto, idioma)
    return [fonema_a_params(f, idioma) for f in fonemas]

def sintetizar_resumen(texto, idioma="es"):
    seq = sintetizar(texto, idioma)
    return {
        "texto": texto,
        "texto_fonetico": nombres_especiales(texto, idioma),
        "idioma": idioma,
        "n": len(seq),
        "secuencia": seq,
    }
