import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/bases_3d'))
import numpy as np, json, math, b3d

def paso_particulas(pos, vel, dt, arrastre):
    vel = vel * (1 - arrastre * dt)
    pos = pos + vel * dt
    return pos, vel

def difundir(c, k):
    c_pad = np.pad(c, 1, mode='edge')
    arriba = c_pad[:-2, 1:-1]
    abajo = c_pad[2:, 1:-1]
    izquierda = c_pad[1:-1, :-2]
    derecha = c_pad[1:-1, 2:]
    c_nueva = c + k * (arriba + abajo + izquierda + derecha - 4 * c)
    return c_nueva

if __name__ == '__main__':
    c = np.zeros((64, 64))
    c[22:42, 22:42] = 1.0
    for _ in range(60):
        c = difundir(c, 0.2)
    img = 255 * (1 - c / c.max())
    img = img.astype(np.uint8)
    from PIL import Image
    Image.fromarray(img).save('b5_fluido.png')
