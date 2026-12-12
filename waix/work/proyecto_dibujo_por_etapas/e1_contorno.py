import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor

img = trazos.lienzo(200, 200)
pts = [(30, 30), (170, 40), (160, 170), (40, 160)]
trazos.contorno(img, pts, 5)
trazos.linea(img, (60, 60), (140, 140), 2)
trazos.guardar(img, 'e1_contorno.png')
