from red import decidir

def pasar(pesos, huecos):
    contador = 0
    for h in huecos:
        decision = decidir(pesos, [h])
        if (h > 0.5) == decision:
            contador += 1
        else:
            break
    return contador
