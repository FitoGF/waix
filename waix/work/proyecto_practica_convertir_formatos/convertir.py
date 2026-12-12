import csv
import json
import os
from PIL import Image


def convertir(origen, destino):
    if not isinstance(origen, str) or not isinstance(destino, str):
        raise ValueError("Origen y destino deben ser cadenas")
    
    if not os.path.exists(origen):
        raise FileNotFoundError(f"Archivo origen no encontrado: {origen}")
    
    ext_origen = os.path.splitext(origen)[1].lower()
    ext_destino = os.path.splitext(destino)[1].lower()
    
    # CSV -> JSON
    if ext_origen == '.csv' and ext_destino == '.json':
        with open(origen, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            data = list(reader)
        with open(destino, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    
    # JSON -> CSV
    elif ext_origen == '.json' and ext_destino == '.csv':
        with open(origen, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if not isinstance(data, list) or not data:
            raise ValueError("JSON debe ser una lista no vacía de diccionarios")
        fieldnames = data[0].keys()
        with open(destino, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
    
    # Imágenes: PNG, JPG, WEBP
    elif ext_origen in ('.png', '.jpg', '.jpeg', '.webp') and ext_destino in ('.png', '.jpg', '.jpeg', '.webp'):
        with Image.open(origen) as img:
            if ext_destino in ('.jpg', '.jpeg'):
                if img.mode in ('RGBA', 'LA', 'P'):
                    img = img.convert('RGB')
            img.save(destino)
    
    else:
        raise ValueError(f"Conversión no soportada: {ext_origen} -> {ext_destino}")
