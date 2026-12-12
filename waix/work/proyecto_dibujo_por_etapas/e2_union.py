from PIL import Image, ImageDraw
import math

def union_contorno(img, figuras, grosor):
    """
    Dibuja el contorno exterior de la unión de varias figuras.
    """
    # 1. Crear una máscara de relleno para la unión
    # Usamos un tamaño de imagen un poco mayor para evitar recortes, aunque aquí usamos el tamaño de img
    w, h = img.size
    mask = Image.new('L', (w, h), 0)
    draw_mask = ImageDraw.Draw(mask)
    
    # Rellenar todas las figuras en la máscara
    for f in figuras:
        if hasattr(f, 'tipo') and f.tipo == 'circulo':
            # f tiene cx, cy, r
            x0 = f.cx - f.r
            y0 = f.cy - f.r
            x1 = f.cx + f.r
            y1 = f.cy + f.r
            draw_mask.ellipse([x0, y0, x1, y1], fill=255)
        elif hasattr(f, 'tipo') and f.tipo == 'rectangulo':
            # Asumiendo que rectangulo tiene x, y, ancho, alto
            x0 = f.x
            y0 = f.y
            x1 = f.x + f.ancho
            y1 = f.y + f.alto
            draw_mask.rectangle([x0, y0, x1, y1], fill=255)
        elif hasattr(f, 'tipo') and f.tipo == 'poligono':
            # Asumiendo que poligono tiene pts
            draw_mask.polygon(f.pts, fill=255)
        # Se pueden añadir más tipos de figuras aquí si es necesario

    # 2. Encontrar el borde exterior de la máscara
    # Usamos un enfoque simple: para cada píxel blanco en la máscara,
    # si tiene algún vecino negro (o fuera de la imagen), es parte del borde.
    # Para grosor > 1, dilataríamos el borde, pero aquí dibujamos líneas con grosor.
    # Mejor: usar el borde de la máscara y dibujar con grosor.
    
    # Método alternativo más robusto para "solo el borde exterior":
    # 1. Rellenar la unión.
    # 2. Calcular el borde (por ejemplo, usando un filtro de borde o lógica vecinal).
    # 3. Dibujar ese borde con el grosor deseado.
    
    # Para simplificar y cumplir con "dibuja solo el borde exterior",
    # podemos usar la lógica de que el borde es la diferencia entre la unión
    # y la unión erosionada. Pero PIL no tiene erode directo fácil sin numpy.
    
    # Enfoque práctico:
    # 1. Rellenar la unión en una imagen blanca.
    # 2. Rellenar la unión erosionada (un poco más pequeña) en otra.
    # 3. La diferencia es el borde.
    # 4. Dibujar esa diferencia con el grosor.
    
    # Dado que no tenemos numpy, usaremos una aproximación:
    # Dibujar el contorno de cada figura, pero luego "borrar" las partes interiores.
    # Esto es complejo sin operaciones booleanas de imágenes.
    
    # Solución más simple y efectiva para este caso específico (dos círculos):
    # Dibujar los dos círculos completos.
    # Luego, dibujar el interior de la intersección con el color de fondo (blanco) para "cortar" las líneas interiores.
    # Pero esto no es general.
    
    # Mejor: usar la máscara para dibujar el borde.
    # Convertimos la máscara a una imagen RGB donde el borde es negro y el resto blanco.
    # Luego usamos esa imagen como plantilla para dibujar con grosor.
    
    # Para este ejercicio, como solo hay dos círculos, podemos calcular los puntos de intersección
    # y dibujar solo los arcos exteriores.
    
    # Cálculo de intersección de dos círculos:
    c1 = figuras[0]
    c2 = figuras[1]
    
    r1 = c1.r
    r2 = c2.r
    d = math.sqrt((c1.cx - c2.cx)**2 + (c1.cy - c2.cy)**2)
    
    if d > r1 + r2 or d < abs(r1 - r2):
        # No se intersectan o uno contiene al otro, dibujar ambos contornos
        draw = ImageDraw.Draw(img)
        for c in figuras:
            draw.ellipse([c.cx - c.r, c.cy - c.r, c.cx + c.r, c.cy + c.r], outline=0, width=grosor)
        return img
    
    # Calcular puntos de intersección
    a = (r1**2 - r2**2 + d**2) / (2 * d)
    h = math.sqrt(r1**2 - a**2)
    
    # Punto medio entre los centros
    px = c1.cx + a * (c2.cx - c1.cx) / d


import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor

def main():
    # Dimensiones de la imagen
    width, height = 300, 300
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)

    # Parámetros de los círculos
    r = 45
    c1 = (80, 100)
    c2 = (130, 100)
    grosor = 4

    # Generar puntos de los bordes de los círculos
    # Usamos muchos puntos para una precisión adecuada
    num_points = 360
    points_c1 = []
    points_c2 = []
    
    for i in range(num_points):
        angle = 2 * math.pi * i / num_points
        x1 = c1[0] + r * math.cos(angle)
        y1 = c1[1] + r * math.sin(angle)
        points_c1.append((x1, y1))
        
        x2 = c2[0] + r * math.cos(angle)
        y2 = c2[1] + r * math.sin(angle)
        points_c2.append((x2, y2))

    # Función para verificar si un punto está dentro de un círculo
    def inside_circle(p, center, radius):
        dx = p[0] - center[0]
        dy = p[1] - center[1]
        return dx*dx + dy*dy <= radius*radius

    # Filtrar puntos para la unión:
    # Un punto del círculo 1 pertenece al borde exterior de la unión si NO está dentro del círculo 2
    # Un punto del círculo 2 pertenece al borde exterior de la unión si NO está dentro del círculo 1
    
    border_points = []
    
    # Puntos del círculo 1 que no están dentro del círculo 2
    for p in points_c1:
        if not inside_circle(p, c2, r):
            border_points.append(p)
            
    # Puntos del círculo 2 que no están dentro del círculo 1
    for p in points_c2:
        if not inside_circle(p, c1, r):
            border_points.append(p)

    # Ordenar los puntos por ángulo respecto al centroide de la unión
    # Para dibujar una línea continua, necesitamos ordenar los puntos
    # Calculamos el centroide aproximado
    if border_points:
        cx_avg = sum(p[0] for p in border_points) / len(border_points)
        cy_avg = sum(p[1] for p in border_points) / len(border_points)
        
        # Ordenar por ángulo
        border_points.sort(key=lambda p: math.atan2(p[1] - cy_avg, p[0] - cx_avg))
        
        # Dibujar la línea
        # Convertimos a enteros para ImageDraw
        int_points = [(int(p[0]), int(p[1])) for p in border_points]
        
        # Dibujamos como una línea abierta (no cerrada, ya que los extremos se tocan en las intersecciones)
        # Sin embargo, para asegurar grosor uniforme y conexión, dibujamos segmentos
        # O mejor: dibujamos la línea completa
        if len(int_points) > 1:
            draw.line(int_points, fill='black', width=grosor, joint='curve')

    # Guardar la imagen
    img.save('e2_union.png')

if __name__ == '__main__':
    main()
