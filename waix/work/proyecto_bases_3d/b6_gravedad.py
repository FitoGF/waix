def b6_gravedad(tmax=15.0): 
    if not isinstance(tmax, float) or tmax < 0:
        raise ValueError("t_max must be a positive number")
    
    y = [caida(0, v0, g, dt, t_max, e) for _ in range(tmax)]
    
    return y

def dibuja_caida(caída_funcion, t_max=15.0):
    if not isinstance(t_max, float) or t_max < 0:
        raise ValueError("t_max must be a positive number")
    
    y = [caida(0, v0, g, dt, t_max, e) for _ in range(tmax)]
    
    return y


import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/bases_3d'))
import numpy as np, json, math, b3d

def caida(y0, v0, g, dt, t_max, e):
    t = 0.0
    y = y0
    v = v0
    pts = [(0.0, y0)]
    while t < t_max:
        v -= g * dt
        y += v * dt
        t += dt
        if y < 0:
            pts.append((t, 0.0))
            y = 0.0
            v = -v * e
            if e == 0:
                break
        pts.append((t, y))
    return pts

def alcance(v0, angulo_grados, g, dt):
    a = math.radians(angulo_grados)
    vx = v0 * math.cos(a)
    vy = v0 * math.sin(a)
    x = 0.0
    y = 0.0
    t = 0.0
    while y >= 0:
        vy -= g * dt
        y += vy * dt
        x += vx * dt
        t += dt
    return x

if __name__ == '__main__':
    from PIL import Image, ImageDraw
    pts = caida(10, 0, 9.8, 0.01, 6, 0.8)
    img = Image.new('RGB', (160, 120), 'white')
    d = ImageDraw.Draw(img)
    max_y = max(p[1] for p in pts)
    max_t = max(p[0] for p in pts)
    for i in range(len(pts) - 1):
        x1 = int(pts[i][0] / max_t * 150) + 5
        y1 = int(115 - (pts[i][1] / max_y * 110))
        x2 = int(pts[i+1][0] / max_t * 150) + 5
        y2 = int(115 - (pts[i+1][1] / max_y * 110))
        d.line([(x1, y1), (x2, y2)], fill='black', width=1)
    img.save('b6_rebote.png')
