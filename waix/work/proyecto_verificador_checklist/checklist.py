def faltantes(marcados: dict, lista: list) -> list:
    falt = []
    for punto in lista:
        if not marcados.get(punto, False):
            falt.append(punto)
    return falt


def puede_entregar(marcados:dict, lista:list):  # returns bool
    return not faltantes(marcados, lista)


def siguiente_paso(marcados: dict, lista: list) -> str:
    for item in lista:
        if not marcados.get(item, False):
            return item
    return ''


def resumen(marcados:dict, lista:list):
    total = len(lista)
    hechos = sum(1 for item in lista if marcados.get(item, False))
    pendientes = faltantes(marcados, lista)
    if pendientes:
        return f"{hechos}/{total} listos · falta: {pendientes[0]}"
    return f"{total}/{total} listos"
