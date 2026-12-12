from PIL import Image

def achicar(ruta, ancho, salida):
    img = Image.open(ruta)
    ancho_original, alto_original = img.size
    alto_nuevo = int(alto_original * (ancho / ancho_original))
    img_redim = img.resize((ancho, alto_nuevo))
    img_redim.save(salida)

def girar(ruta, grados, salida):
    img = Image.open(ruta)
    img_girada = img.rotate(grados, expand=True)
    img_girada.save(salida)

def a_gris(ruta, salida):
    img = Image.open(ruta)
    img_gris = img.convert('L')
    img_gris.save(salida)

def recortar(ruta, caja, salida):
    img = Image.open(ruta)
    img_recortada = img.crop(caja)
    img_recortada.save(salida)
