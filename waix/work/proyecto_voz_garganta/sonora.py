def es_sonora(letra: str) -> bool:
    """True si la letra representa un sonido sonoro (cuerdas vocales vibran)."""
    if not letra:
        return False
    ch = letra.lower()
    sonoras = set("aeiouáéíóúübdgmnrlly")
    return ch in sonoras
