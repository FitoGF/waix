def metricas(pago, km, minutos):
    if km == 0:
        por_km = 0
    else:
        por_km = round(pago / km, 2)
    
    if minutos == 0:
        por_hora = 0
    else:
        por_hora = round(pago / (minutos / 60), 2)
    
    return {'por_km': por_km, 'por_hora': por_hora}
