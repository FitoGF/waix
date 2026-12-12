import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor

def dibujar_triangulo():
    img = trazos.lienzo(200, 200)
    f = geometria.triangulo((50, 150), (150, 150), (100, 50))
    geometria.dibujar(img, f, 3)
    trazos.guardar(img, 'e2_triangulo.png')

def dibujar_cuadrado():
    img = trazos.lienzo(200, 200)
    f = geometria.cuadrado(50, 50, 100)
    f = geometria.rotar(f, 30)
    geometria.dibujar(img, f, 3)
    trazos.guardar(img, 'e2_cuadrado.png')

def dibujar_rectangulo():
    img = trazos.lienzo(200, 200)
    f = geometria.rectangulo(30, 65, 140, 70)
    f = geometria.espejo(f)
    f = geometria.trasladar(f, 5, 0)
    geometria.dibujar(img, f, 3)
    trazos.guardar(img, 'e2_rectangulo.png')

def dibujar_elipse():
    img = trazos.lienzo(200, 200)
    f = geometria.elipse(100, 100, 70, 35, 0)
    geometria.dibujar(img, f, 3)
    trazos.guardar(img, 'e2_elipse.png')

if __name__ == '__main__':
    dibujar_triangulo()
    dibujar_cuadrado()
    dibujar_rectangulo()
    dibujar_elipse()
