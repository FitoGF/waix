import time

def cerrar(d, t0, fuentes):
    r = dict(d)
    r['s'] = round(time.time() - t0, 1)
    r['intentos'] = list(fuentes)
    return r
