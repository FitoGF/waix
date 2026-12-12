import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/bases_3d'))
import numpy as np, json, math, b3d

def uv_esfera(n):
    u = 0.5 + math.atan2(n[0], -n[2]) / (2 * math.pi)
    v = 0.5 - math.asin(n[1]) / math.pi
    return u, v

def guardar_png(img, filename):
    from PIL import Image
    Image.fromarray(img.astype(np.uint8)).save(filename)

def main():
    W, H = 160, 160
    img = np.full((H, W, 3), 255, dtype=np.float64)
    
    centro = np.array([0.0, 0.0, 4.0])
    r = 1.0
    L = b3d.normalizar((-1, 1, -1))
    tex = b3d.damero(256, 8)
    
    for y in range(H):
        for x in range(W):
            # Proyección inversa simple (perspectiva)
            # Asumiendo cámara en (0,0,0) mirando hacia +z
            # f = 100, cx = 80, cy = 80 (estándar de la etapa 1)
            f = 100.0
            cx, cy = 80.0, 80.0
            
            # Coordenadas en el plano de imagen (centrado)
            px = (x - cx) / f
            py = -(y - cy) / f
            
            # Rayo desde el origen
            # Intersección con esfera: |t*d - c|^2 = r^2
            # t^2 - 2t(d·c) + |c|^2 - r^2 = 0
            d = np.array([px, py, 1.0])
            c = centro
            
            a = np.dot(d, d)
            b = -2.0 * np.dot(d, c)
            cc = np.dot(c, c) - r*r
            
            disc = b*b - 4*a*cc
            if disc < 0:
                continue
            
            sqrt_disc = math.sqrt(disc)
            t1 = (-b - sqrt_disc) / (2*a)
            t2 = (-b + sqrt_disc) / (2*a)
            
            # Elegir la intersección más cercana positiva
            t = None
            if t1 > 1e-6:
                t = t1
            elif t2 > 1e-6:
                t = t2
            else:
                continue
            
            # Punto de intersección
            p = t * d
            
            # Normal
            n = (p - centro) / r
            
            # Coordenadas UV
            u, v = uv_esfera(n)
            
            # Muestrear textura
            # b3d.muestrear devuelve un escalar o vector? 
            # damero(256, 8) probablemente devuelve un array 2D de valores (230 o 40)
            # muestrear(tex, u, v) devuelve el valor en ese punto.
            # Asumamos que devuelve un valor escalar (gris) o un vector RGB.
            # Dado que damero es 230 y 40, es monocromático.
            # Si muestrear devuelve un escalar, lo convertimos a RGB.
            val = b3d.muestrear(tex, u, v)
            
            # Si val es un array, tomamos el primer canal o promediamos
            if isinstance(val, np.ndarray):
                if val.size == 1:
                    val = val[0]
                else:
                    val = val[0] # Asumir canal R o similar
            
            # Luz
            n_dot_l = np.dot(n, L)
            luz = 0.2 + 0.8 * max(0.0, n_dot_l)
            
            # Color final
            color = val * luz
            
            # Recortar a [0, 255]
            color = np.clip(color, 0, 255)
            
            img[y, x] = [color, color, color]
            
    guardar_png(img, 'b3_textura.png')

if __name__ == '__main__':
    main()
