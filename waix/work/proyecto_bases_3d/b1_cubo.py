import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/bases_3d'))
import numpy as np, json, math, b3d

def proyectar(p, f=100, cx=80, cy=80):
    u = cx + f * p[:, 0] / p[:, 2]
    v = cy - f * p[:, 1] / p[:, 2]
    return np.column_stack((u, v))

V, A, F = b3d.cubo(2)
R = b3d.rot_x(20) @ b3d.rot_y(30)
Vt = b3d.transformar(V, R, (0, 0, 5))
P2d = proyectar(Vt)
img = b3d.lienzo(160, 160)
for i, j in A:
    b3d.linea(img, P2d[i], P2d[j], 2)
b3d.guardar(img, 'b1_cubo.png')
with open('b1_cubo.json', 'w') as f:
    json.dump({'puntos2d': P2d.tolist()}, f)
