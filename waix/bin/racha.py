def actualizar(rachas, nombres, ok, n=3):
    for nombre in nombres:
        if nombre not in rachas:
            rachas[nombre] = 0
        rachas[nombre] = rachas[nombre] + 1 if ok else 0
    return sorted(k for k, v in rachas.items() if v >= n)

def modo(rachas, nombre, n=3):
    return 'directo' if rachas.get(nombre, 0) >= n else 'bloque'
