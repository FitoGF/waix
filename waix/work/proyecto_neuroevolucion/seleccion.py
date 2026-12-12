def mejores(poblacion, puntajes, k):
    pares = list(zip(puntajes, poblacion))
    pares.sort(key=lambda x: x[0], reverse=True)
    return [ind for _, ind in pares[:k]]
