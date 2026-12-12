import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor

def main():
    # Casa: cuadrado base, triángulo techo, rectángulo chimenea
    # Coordenadas relativas a un lienzo de 400x300
    base = geometria.cuadrado(100, 100, 150)
    techo = geometria.triangulo((100, 100), (250, 100), (175, 30))
    chimenea = geometria.rectangulo(200, 50, 20, 50)
    
    figs = [base, techo, chimenea]
    
    # La función dibuja el contorno exterior y devuelve la imagen
    img = silueta_geo.dibujar_contorno(figs, ancho=400, alto=300, grosor=5)
    
    trazos.guardar(img, "e3_casa.png")

if __name__ == "__main__":
    main()
