import json
import os
def recordar_objeto(memoria, nombre, detalle):
    if 'ultimo' not in memoria:
        memoria['ultimo'] = {}
    
    memoria['ultimo'][nombre] = detalle
    
    return memoria
