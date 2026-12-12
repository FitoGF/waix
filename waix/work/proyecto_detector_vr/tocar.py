def objeto_en_toque(objetos, tx, ty):
    mejor = None
    mejor_area = None
    for obj in objetos:
        x = obj['x']
        y = obj['y']
        w = obj['w']
        h = obj['h']
        if x <= tx <= x + w and y <= ty <= y + h:
            area = w * h
            if mejor_area is None or area < mejor_area:
                mejor_area = area
                mejor = obj['nombre']
    return mejor
