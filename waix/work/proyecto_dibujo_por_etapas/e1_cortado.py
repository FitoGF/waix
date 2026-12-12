import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor

img = trazos.lienzo(200, 200)
pts_cortado = [(20, 50), (180, 50)]
trazos.trazo_cortado(img, pts_cortado, 3, 20, 10)
pts_continuo = [(20, 150), (180, 150)]
trazos.linea(img, pts_continuo[0], pts_continuo[1], 3)
trazos.guardar(img, 'e1_cortado.png')
