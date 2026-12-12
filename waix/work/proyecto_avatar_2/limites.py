def pegar_borde(x, y, w, h, W, H):
    # Limitar y entre 0 y H-h
    y = max(0, min(y, H - h))
    
    # Calcular centro del rectángulo
    centro_x = x + w / 2
    
    # Pegar al borde izquierdo o derecho según el centro
    if centro_x < W / 2:
        x = 0
    else:
        x = W - w
    
    return int(x), int(y)
