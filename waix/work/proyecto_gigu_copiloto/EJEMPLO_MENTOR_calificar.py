# Ejemplo mentor (COMPOSER). NO uses clases. Firma exacta:
def color(por_km, por_hora, meta_km, meta_hora):
    if por_km < meta_km * 0.7 or por_hora < meta_hora * 0.7:
        return "rojo"
    if por_km >= meta_km and por_hora >= meta_hora:
        return "verde"
    return "amarillo"
