def partes(texto):
    palabras = texto.split()
    verbo = ''
    archivo = ''
    funcion = ''
    if palabras:
        verbo = palabras[0].lower()
    for p in palabras:
        if p.endswith(('.py', '.sh', '.json', '.txt')):
            archivo = p
            break
    import re
    m = re.search(r'(\w+)\s*\(', texto)
    if m:
        funcion = m.group(1)
    return {'verbo': verbo, 'archivo': archivo, 'funcion': funcion}


def esencia(texto, max_palabras=25):
    p = partes(texto)
    verbo, archivo, funcion = p['verbo'], p['archivo'], p['funcion']
    prefijo = f"{verbo} {archivo} {funcion}:"
    goal = ""
    if ':' in texto:
        after = texto.split(':', 1)[1].strip()
        first_sentence = after.split('.')[0].strip()
        if first_sentence:
            goal = first_sentence
    palabras_prefijo = prefijo.split()
    palabras_goal = goal.split()
    total = len(palabras_prefijo) + len(palabras_goal)
    if total <= max_palabras:
        return prefijo + (" " + goal if goal else "")
    disponibles = max_palabras - len(palabras_prefijo)
    if disponibles <= 0:
        return prefijo
    goal_corto = " ".join(palabras_goal[:disponibles])
    return prefijo + " " + goal_corto
