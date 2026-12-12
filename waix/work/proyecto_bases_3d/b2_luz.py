import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/bases_3d'))
import numpy as np, json, math, b3d

def lambert(n, L):
    return np.maximum(0, np.sum(n * L, axis=-1))

def main():
    H, W = 160, 160
    D = b3d.rayos(H, W, 100, (80, 80))
    L = b3d.normalizar((-1, 1, -1))
    centro = np.array([0, 0, 4])
    r = 1
    y0 = -1

    ts = b3d.choque_esfera(np.zeros((H, W, 3)), D, centro, r)
    tp = b3d.choque_plano_y(np.zeros((H, W, 3)), D, y0)

    img = np.full((H, W), 255, dtype=np.uint8)

    esf = ts < tp
    piso = ~esf & (tp < np.inf)

    if np.any(esf):
        P = D * ts[..., np.newaxis]
        N = b3d.normalizar(P - centro)
        lum = lambert(N, L)
        val = 255 * (0.1 + 0.9 * lum)
        img[esf] = val[esf].astype(np.uint8)

    if np.any(piso):
        Pp = D * tp[..., np.newaxis]
        sombra = b3d.choque_esfera(Pp, L, centro, r) < np.inf
        val_piso = np.where(sombra, 90, 200)
        img[piso] = val_piso[piso].astype(np.uint8)

    from PIL import Image
    Image.fromarray(img, mode='L').save('b2_luz.png')

if __name__ == '__main__':
    main()
