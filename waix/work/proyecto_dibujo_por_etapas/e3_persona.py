import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor
import numpy as np
from PIL import Image

def main():
    cabeza = geometria.circulo(100, 80, 30)
    torso = geometria.rectangulo(70, 110, 60, 80)
    brazo_izq = geometria.rectangulo(40, 120, 20, 60)
    brazo_der = geometria.rectangulo(140, 120, 20, 60)
    pierna_izq = geometria.rectangulo(80, 190, 20, 70)
    pierna_der = geometria.rectangulo(110, 190, 20, 70)
    
    figs = [cabeza, torso, brazo_izq, brazo_der, pierna_izq, pierna_der]
    
    img = silueta_geo.dibujar_contorno(figs, grosor=5)
    
    if isinstance(img, np.ndarray):
        pil_img = Image.fromarray(img)
        pil_img.save('e3_persona.png')
    else:
        img.save('e3_persona.png')

if __name__ == '__main__':
    main()
