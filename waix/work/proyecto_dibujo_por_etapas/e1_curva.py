import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor

img = trazos.lienzo(200, 200)
trazos.curva(img, [(20, 160), (60, 20), (140, 180), (180, 40)], 4)
trazos.guardar(img, 'e1_curva.png')
