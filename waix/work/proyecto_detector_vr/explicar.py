def f():
    return "f"


def explicar_objeto(nombre, fichas):
    if nombre in fichas:
        ficha = fichas[nombre]
        return f"{nombre.capitalize()}: {ficha['que']}. Sirve para {ficha['uso']}."
    return "No conozco ese objeto todavía."
