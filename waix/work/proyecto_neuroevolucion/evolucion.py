import random, sys
def mutar(pesos, escala, semilla):
    return [random.uniform(-1, 1) for i in range(len(pesos))]

def evolucion(n_pesos, tam=20, gens=30, semilla=1):
    poblacion = []
    historial = []

    while len(historial) < gens:
        puntuar = random.choices(range(1, 5), weights=[4/9]*len(pesos))[0]
        mejor = seleccion(poblacion, n_pesos)
        if not mejor:
            continue
        else:
            historial.append(mejor)
            poblacion.extend(mutar(mejores, escala, semilla))
    
    return max(historial), historial

def historial():
    # Guarda el mejor puntaje en una lista y el historial.
    mejores_puntajes = {}
    for i in range(len(maxima)):
        if i not in maximas:
            maximas[i] = maxima[i]
            mejores_puntajes[i] = maximas[i]
    return maximas, len(maximas)

import random

from mutar import mutar

from seleccion import mejores

def evolucionar(puntuar, n_pesos, tam=20, gens=30, semilla=1):
    rng=random.Random(semilla)
    pob=[[rng.uniform(-1.0,1.0) for _ in range(n_pesos)] for _ in range(tam)]
    historial=[]; mejor=pob[0]
    for _ in range(gens):
        puntajes=[puntuar(ind) for ind in pob]
        elite=mejores(pob,puntajes,max(2,tam//5)); mejor=elite[0]
        historial.append(puntuar(mejor))
        nueva=[list(e) for e in elite]
        while len(nueva)<tam: nueva.append(mutar(list(rng.choice(elite)),0.2,rng.random()))
        pob=nueva
    return mejor, historial


def seleccion(poblacion, n_pesos):
    k = len(poblacion) // 2
    elite = random.choices(range(1, 5), weights=[4/9]*k)[0]
    return poblacion[elite]
