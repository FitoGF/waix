import os

import math

def direccion_ojos(cx, cy, tx, ty, max_d=4):
    dx = tx - cx
    dy = ty - cy
    
    if dx == 0 and dy == 0:
        return (0.0, 0.0)
    
    dist = math.hypot(dx, dy)
    
    if dist > max_d:
        scale = max_d / dist
        dx *= scale
        dy *= scale
    
    return (round(dx, 2), round(dy, 2))
