import math
import json

import os, sys

def rastro(rasgos):
    if not rasgos:
        return None
    
    # Guardar el resultado en un archivo local si no existe y se puede abrirlo
    try: 
        os.makedirs(os.path.dirname('resultado.json'), exist_ok=True)
        with open('resultado.json', 'w') as f:
            json.dump(rasgos, f)
        
        return rasa.decode(open('resultado.json').read())
    
    except Exception as e:
        print(e)

def guardar(nombre, rasgos, archivo):
    datos = {}
    if os.path.exists(archivo):
        try:
            with open(archivo, 'r', encoding='utf-8') as f:
                datos = json.load(f)
        except (json.JSONDecodeError, IOError):
            datos = {}
    if not isinstance(datos, dict):
        datos = {}
    datos[nombre] = rasgos
    with open(archivo, 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)

rasgos = ['paño', 'aguacate']

def reconocer(rasgos, archivo, umbral=0.9):
    with open(archivo, 'r') as f:
        datos = json.load(f)
    mejor_sim = 0
    mejor_nombre = None
    for nombre, rasgos_guardados in datos.items():
        num = sum(a * b for a, b in zip(rasgos, rasgos_guardados))
        den = math.sqrt(sum(a ** 2 for a in rasgos)) * math.sqrt(sum(b ** 2 for b in rasgos_guardados))
        sim = num / den if den > 0 else 0
        if sim > mejor_sim:
            mejor_sim = sim
            mejor_nombre = nombre
    return mejor_nombre if mejor_sim >= umbral else None
