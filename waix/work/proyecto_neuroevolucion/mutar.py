import random


def mutar(pesos, escala, semilla):
    rng = random.Random(semilla)
    return [p + rng.uniform(-escala, escala) for p in pesos]
