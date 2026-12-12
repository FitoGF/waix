def fichas():  # returns list[tuple]
    resultado = []
    for a in range(7):
        for b in range(a, 7):
            resultado.append((a, b))
    return resultado


def puede_jugar(ficha: tuple, extremo: int) -> bool:
    return extremo in ficha
