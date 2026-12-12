from zonas import puntuar_zona
from zonas import puntuar_zona

def mejor_rango(arriba_del_todo, viajos):
    if not viajos:
        return (0, 0)
    
    zona_maxima = max(viajos, key=lambda x: x[1])[1]
    
    for i in range(2, len(viajos)):
        zona_minima = min(viajos[i], key=lambda x: x[1])
        
        if zona_minima >= zona_maxima:
            return (0, 0)
            
    return (zona_maxima, max_vias[vias.index(zona_maxima) + 1:])


# rango.py stub
# def mejor_rango(viajes):
#   viajes: list[{hora, por_hora}] -> (hora_min, hora_max) del máximo por_hora; [] -> None
