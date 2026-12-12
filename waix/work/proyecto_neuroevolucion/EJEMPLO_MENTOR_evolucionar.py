# Neuroevolución — paso 4 (Ejemplo mentor)
import random
from mutar import mutar
from seleccion import mejores

def evolucionar(puntuar, n_pesos, tam=20, gens=30, semilla=1):
    rng = random.Random(semilla)
    pob = [[rng.uniform(-1.0, 1.0) for _ in range(n_pesos)] for _ in range(tam)]
    historial = []
    mejor = pob[0]
    for _ in range(gens):
        puntajes = [puntuar(ind) for ind in pob]
        elite_n = max(2, tam // 5)
        elite = mejores(pob, puntajes, elite_n)
        mejor = elite[0]
        historial.append(puntuar(mejor))
        nueva = [list(e) for e in elite]
        while len(nueva) < tam:
            padre = rng.choice(elite)
            hija = mutar(list(padre), 0.2, rng.random())
            nueva.append(hija)
        pob = nueva
    return mejor, historial
