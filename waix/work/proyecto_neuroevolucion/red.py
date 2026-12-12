def decidir(pesos, entradas):
    total = 0
    for i in range(len(entradas)):
        total += pesos[i] * entradas[i]
    total += pesos[-1]
    return total > 0
