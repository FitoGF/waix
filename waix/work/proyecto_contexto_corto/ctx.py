def tokens_aprox(texto):
    return (len(texto) + 3) // 4


def cabe(mensajes, ctx, reserva):
    total = 0
    for m in mensajes:
        total += tokens_aprox(m.get('content', ''))
    return total + reserva <= ctx


def fragmento(texto, nombre, margen):
    lineas = texto.splitlines()
    inicio = -1
    for i, linea in enumerate(lineas):
        if linea.lstrip().startswith(f"def {nombre}("):
            inicio = i
            break
    if inicio == -1:
        return ""
    start = max(0, inicio - margen)
    fin = len(lineas)
    for i in range(inicio + 1, len(lineas)):
        linea = lineas[i]
        if linea.strip() != "" and not linea.startswith((" ", "\t")):
            fin = i
            break
    bloque = lineas[start:fin]
    while bloque and bloque[-1].strip() == "":
        bloque.pop()
    return "\n".join(bloque)


def recortar(texto, ctx_tokens, nombre):
    if tokens_aprox(texto) <= ctx_tokens:
        return texto
    
    frag = fragmento(texto, nombre, 3)
    
    if frag and tokens_aprox(frag) <= ctx_tokens:
        return frag
    
    base = frag if frag else texto
    return base[:ctx_tokens * 4]
