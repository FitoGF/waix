import json
from a_codigo import generar
from a_humano import explicar
import a_codigo
import a_humano

def ida_y_vuelta(pedido: str) -> bool:
    """
    Genera código a partir de un pedido, toma la primera línea,
    la explica y verifica que la explicación contenga 'def'.
    """
    codigo = generar(pedido)
    if not codigo:
        return False
    
    lineas = codigo.strip().split('\n')
    if not lineas:
        return False
        
    primera_linea = lineas[0].strip()
    if not primera_linea:
        return False
        
    explicacion = explicar(primera_linea)
    return 'def' in explicacion.lower()
