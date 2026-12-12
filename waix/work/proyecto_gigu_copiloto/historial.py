def mejor_hora(viajes):
    if not viajes:
        return -1
    por = {}
    for v in viajes:
        por.setdefault(v["hora"], []).append(v["por_hora"])
    promedios = {h: sum(xs) / len(xs) for h, xs in por.items()}
    return max(promedios, key=promedios.get)
