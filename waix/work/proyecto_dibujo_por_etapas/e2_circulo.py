import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor

def main():
    img = trazos.lienzo(200, 200)
    c = geometria.circulo(100, 100, 40)
    geometria.dibujar(img, c, 3)
    trazos.guardar(img, 'e2_circulo.png')

if __name__ == '__main__':
    main()
