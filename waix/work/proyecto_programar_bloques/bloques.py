def traducir(lista):
    lineas = []
    for b in lista:
        if b['b'] == 'leer':
            lineas.append(f"t = open({b['ruta']!r}).read()")
        elif b['b'] == 'buscar':
            lineas.append(f"print({b['texto']!r} in t)")
        elif b['b'] == 'reemplazar':
            lineas.append(f"t = t.replace({b['viejo']!r}, {b['nuevo']!r}, 1)")
        elif b['b'] == 'insertar_despues':
            lineas.append(f"t = t.replace({b['ancla']!r}, {b['ancla']!r} + {b['texto']!r}, 1)")
        elif b['b'] == 'guardar':
            lineas.append(f"open({b['ruta']!r}, 'w').write(t)")
    return "\n".join(lineas)
