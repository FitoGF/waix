def registrar(estado, proveedor, hoy):
    if "dia" not in estado:
        estado["dia"] = hoy
        estado["uso"] = {}
    if estado["dia"] != hoy:
        estado["dia"] = hoy
        estado["uso"] = {}
    if proveedor not in estado["uso"]:
        estado["uso"][proveedor] = 0
    estado["uso"][proveedor] += 1
    return estado["uso"][proveedor]

def senal(estado, proveedor, codigo):
    if codigo in (429, 402):
        if "agotados" not in estado:
            estado["agotados"] = {}
        if "dia" not in estado:
            estado["dia"] = ""
        estado["agotados"][estado["dia"]] = estado["agotados"].get(estado["dia"], [])
        if proveedor not in estado["agotados"][estado["dia"]]:
            estado["agotados"][estado["dia"]].append(proveedor)

def puede_usar(estado, proveedor, urgente, limite, reserva=0.25):
    hoy = estado.get("dia", "")
    agotados_hoy = estado.get("agotados", {}).get(hoy, [])
    if proveedor in agotados_hoy:
        return False
    uso = estado.get("uso", {}).get(proveedor, 0)
    if urgente:
        return uso < limite
    else:
        return uso < int(limite * (1 - reserva))
