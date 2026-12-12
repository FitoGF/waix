import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/bases_3d'))
import numpy as np, json, math, b3d

def interpolar(claves, t):
    if t <= claves[0][0]:
        return claves[0][1]
    if t >= claves[-1][0]:
        return claves[-1][1]
    for i in range(len(claves) - 1):
        t0, v0 = claves[i]
        t1, v1 = claves[i+1]
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return claves[-1][1]

def suavizar(x):
    return 3*x*x - 2*x**3

if __name__ == '__main__':
    os.makedirs('b7_frames', exist_ok=True)
    angulos = []
    for i in range(24):
        t = i / 23.0
        ang = 45.0 * suavizar(t)
        angulos.append(ang)
        
        # Cubo de la etapa 1 (8 vértices)
        vertices = np.array([
            [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
            [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]
        ], dtype=float)
        
        # Rotación en Y
        rad_y = math.radians(ang)
        R_y = np.array([
            [math.cos(rad_y), 0, math.sin(rad_y)],
            [0, 1, 0],
            [-math.sin(rad_y), 0, math.cos(rad_y)]
        ])
        
        # Rotación en X (20 grados)
        rad_x = math.radians(20)
        R_x = np.array([
            [1, 0, 0],
            [0, math.cos(rad_x), -math.sin(rad_x)],
            [0, math.sin(rad_x), math.cos(rad_x)]
        ])
        
        # Aplicar rotaciones
        rotados = vertices @ R_y.T @ R_x.T
        
        # Proyectar
        f = 70
        cx, cy = 60, 60
        # Ajustar escala para que quepa en 120x120
        escala = 20.0 
        proj = []
        for p in rotados:
            x, y, z = p
            # Proyección perspectiva simple
            factor = f / (f + z * escala)
            px = cx + x * escala * factor
            py = cy + y * escala * factor
            proj.append([px, py])
            
        # Dibujar
        from PIL import Image, ImageDraw
        img = Image.new('RGB', (120, 120), 'black')
        draw = ImageDraw.Draw(img)
        
        # Aristas del cubo
        aristas = [(0,1), (1,2), (2,3), (3,0), (4,5), (5,6), (6,7), (7,4), (0,4), (1,5), (2,6), (3,7)]
        for a, b in aristas:
            draw.line([proj[a], proj[b]], fill='white', width=1)
            
        img.save(f'b7_frames/f_{i:02d}.png')

    with open('b7_animacion.json', 'w') as fjson:
        json.dump({'angulos': angulos}, fjson)
