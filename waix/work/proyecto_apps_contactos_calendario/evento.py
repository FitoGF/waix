def armar_evento(titulo: str, inicio: str, fin: str) -> dict:
    if not titulo or not titulo.strip():
        raise ValueError("El título no puede estar vacío")
    if fin <= inicio:
        raise ValueError("La fecha de fin debe ser posterior a la de inicio")
    return {
        "titulo": titulo,
        "inicio": inicio,
        "fin": fin
    }
