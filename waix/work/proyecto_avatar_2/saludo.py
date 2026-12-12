import math

def angulos_saludo(t: float) -> dict:
    """
    Devuelve ángulos del brazo para un saludo (mano va y viene).
    t: 0..1 (ciclo completo de ida y vuelta)
    """
    # Normalizar t a 0..2π para un ciclo completo de onda
    phase = 2 * math.pi * t
    
    # Hombro: sube y baja suavemente (30° a 120°)
    hombro = 75 + 45 * math.sin(phase)
    
    # Codo: se extiende y flexiona (90° a 30°) - nunca negativo, max 150
    codo = 60 + 30 * math.sin(phase + math.pi/2)  # desfase para naturalidad
    codo = max(0, min(150, codo))
    
    # Muñeca: rota para acompañar (-30° a 50°)
    muneca = 10 + 40 * math.sin(phase * 2)  # doble frecuencia para detalle
    muneca = max(-70, min(80, muneca))
    
    return {
        'hombro': round(hombro, 1),
        'codo': round(codo, 1),
        'muneca': round(muneca, 1)
    }
