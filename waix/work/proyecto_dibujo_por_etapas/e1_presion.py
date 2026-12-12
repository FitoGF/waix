import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor
img = trazos.lienzo(200, 200)
pts = trazos.bezier_puntos((20,150),(100,20),(180,150))
trazos.trazo_presion(img, pts, 1, 10, 1)
trazos.guardar(img, 'e1_presion.png')
