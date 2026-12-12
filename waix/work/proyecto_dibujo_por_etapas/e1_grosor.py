import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor

img = trazos.lienzo(200, 200)
trazos.linea(img, (20, 50), (180, 50), 2)
trazos.linea(img, (20, 150), (180, 150), 8)
trazos.guardar(img, 'e1_grosor.png')
