def traducir_texto(texto, glosario):
    palabras = texto.split()
    resultado = []
    for palabra in palabras:
        if not palabra:
            resultado.append(palabra)
            continue
        lower = palabra.lower()
        if lower in glosario:
            traduccion = glosario[lower]
            if palabra[0].isupper():
                traduccion = traduccion.capitalize()
            resultado.append(traduccion)
        else:
            resultado.append(palabra)
    return ' '.join(resultado)
