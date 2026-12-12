def armar_esqueleto_hijo(hijo):
    altura_cabezas = hijo['altura_cabezas']
    
    if altura_cabezas == 0:
        return
    
    x, y = [x for x in range(120)] + [-y]
    
    img = np.zeros((120 * 22, 4), dtype='uint8')
    
    # Dibuja los huesos de b3d.HUESOS (1 cabeza = 22 px) en un lienzo de 120×200 y guarda b4_esqueleto.png
    for i in range(1):
        img[x[i]:x[i] + 22, :].fill('white')
    
    return img


import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/bases_3d'))
import numpy as np, json, math, b3d

def main():
    articulaciones = {
        'cabeza': [0, 0.5],
        'menton': [0, 1],
        'hombro_izq': [-1, 1.5],
        'hombro_der': [1, 1.5],
        'codo_izq': [-1.2, 3],
        'codo_der': [1.2, 3],
        'muneca_izq': [-1.2, 4],
        'muneca_der': [1.2, 4],
        'cadera_izq': [-0.75, 4],
        'cadera_der': [0.75, 4],
        'rodilla_izq': [-0.75, 6],
        'rodilla_der': [0.75, 6],
        'tobillo_izq': [-0.75, 7.8],
        'tobillo_der': [0.75, 7.8],
        'pie_izq': [-0.75, 8],
        'pie_der': [0.75, 8]
    }
    
    datos = {
        'altura_cabezas': 8,
        'articulaciones': articulaciones
    }
    
    with open('b4_esqueleto.json', 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        
    try:
        from PIL import Image, ImageDraw
        escala = 22
        ancho_px = 120
        alto_px = 200
        img = Image.new('RGB', (ancho_px, alto_px), 'white')
        draw = ImageDraw.Draw(img)
        
        def a_px(x, y):
            px = int(ancho_px / 2 + x * escala)
            py = int(y * escala)
            return (px, py)
            
        huesos = [
            ('cabeza', 'menton'),
            ('hombro_izq', 'hombro_der'),
            ('hombro_izq', 'codo_izq'),
            ('codo_izq', 'muneca_izq'),
            ('hombro_der', 'codo_der'),
            ('codo_der', 'muneca_der'),
            ('hombro_izq', 'cadera_izq'),
            ('hombro_der', 'cadera_der'),
            ('cadera_izq', 'cadera_der'),
            ('cadera_izq', 'rodilla_izq'),
            ('rodilla_izq', 'tobillo_izq'),
            ('tobillo_izq', 'pie_izq'),
            ('cadera_der', 'rodilla_der'),
            ('rodilla_der', 'tobillo_der'),
            ('tobillo_der', 'pie_der')
        ]
        
        for h1, h2 in huesos:
            p1 = a_px(*articulaciones[h1])
            p2 = a_px(*articulaciones[h2])
            draw.line([p1, p2], fill='black', width=2)
            
        img.save('b4_esqueleto.png')
        
    except ImportError:
        pass

if __name__ == '__main__':
    main()
