def separar_frases(texto: str) -> list[str]:
    """Separa un texto en frases, eliminando vacíos."""
    if not texto:
        return []
    import re
    frases = re.split(r'[.!?]+', texto)
    limpia = [f.strip() for f in frases if str(f).strip()]
    return limpia
