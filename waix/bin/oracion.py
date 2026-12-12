import re

def comillas(texto):
    return re.findall("'(.*?)'", texto)

def a_bloque(texto):
    v = texto.split()[0].lower()
    if v == 'insertar': v = 'insertar_despues'
    if v not in ('leer','buscar','reemplazar','insertar_despues','guardar'):
        return {'b': None, 'faltan': ['verbo']}
    r = {'b': v}
    c = comillas(texto)
    if v == 'buscar':
        if c: r['texto'] = c[0]
    elif v == 'reemplazar':
        if len(c) > 0: r['viejo'] = c[0]
        if len(c) > 1: r['nuevo'] = c[1]
    elif v == 'insertar_despues':
        if len(c) > 0: r['texto'] = c[0]
        if len(c) > 1: r['ancla'] = c[1]
    m = re.search(r"en\s+(.+)$", texto)
    if m: r['ruta'] = m.group(1).strip()
    faltan = []
    if v == 'buscar' and 'texto' not in r: faltan.append('texto')
    if v == 'reemplazar' and 'viejo' not in r: faltan.append('viejo')
    if v == 'reemplazar' and 'nuevo' not in r: faltan.append('nuevo')
    if v == 'insertar_despues' and 'texto' not in r: faltan.append('texto')
    if v == 'insertar_despues' and 'ancla' not in r: faltan.append('ancla')
    if 'ruta' not in r: faltan.append('ruta')
    r['faltan'] = faltan
    return r
