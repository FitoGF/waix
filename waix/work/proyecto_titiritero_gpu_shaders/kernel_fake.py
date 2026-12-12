def sumar_vectores(a, b) -> list[float]:
    if len(a) != len(b):
        raise ValueError("Los vectores deben tener la misma longitud")
    return [x + y for x, y in zip(a, b)]
