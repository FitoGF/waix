def normalizar_puntajes(xs) -> list[float]:
    if not xs:
        return []
    total = sum(xs)
    if total == 0:
        n = len(xs)
        return [1.0 / n] * n
    return [x / total for x in xs]
