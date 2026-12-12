def sumar(cuenta, modo, codigo):
    if modo not in ("directo", "bloques"):
        raise ValueError("modo inválido")
    n = sum(1 for l in codigo.splitlines() if l.strip())
    cuenta[modo] = cuenta.get(modo, 0) + n
    return cuenta

def porcentaje_directo(cuenta):
    t = cuenta.get("directo", 0) + cuenta.get("bloques", 0)
    if t == 0:
        return 0
    return round(cuenta.get("directo", 0) / t * 100)
