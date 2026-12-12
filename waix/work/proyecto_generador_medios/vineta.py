import os

def vineta(texto, salida, ancho=512, alto=384):
    # Escapar caracteres especiales para SVG
    texto_seguro = texto.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    
    # Calcular posiciones
    margen = 20
    borde_grosor = 4
    
    # Personaje: cabeza (círculo) y cuerpo (elipse)
    cabeza_cx = ancho // 4
    cabeza_cy = alto // 2 - 30
    cabeza_r = 40
    cuerpo_cx = ancho // 4
    cuerpo_cy = alto // 2 + 60
    cuerpo_rx = 35
    cuerpo_ry = 70
    
    # Globo de diálogo
    globo_x = ancho // 2 + 20
    globo_y = alto // 3
    globo_ancho = ancho // 2 - 60
    globo_alto = 100
    globo_rx = 15
    globo_ry = 15
    
    # Texto centrado en el globo
    texto_x = globo_x + globo_ancho // 2
    texto_y = globo_y + globo_alto // 2 + 5
    
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}">
  <!-- Borde de la viñeta -->
  <rect x="{borde_grosor//2}" y="{borde_grosor//2}" width="{ancho - borde_grosor}" height="{alto - borde_grosor}" fill="white" stroke="black" stroke-width="{borde_grosor}"/>
  
  <!-- Personaje: cuerpo -->
  <ellipse cx="{cuerpo_cx}" cy="{cuerpo_cy}" rx="{cuerpo_rx}" ry="{cuerpo_ry}" fill="#e8c5a0" stroke="black" stroke-width="2"/>
  
  <!-- Personaje: cabeza -->
  <circle cx="{cabeza_cx}" cy="{cabeza_cy}" r="{cabeza_r}" fill="#e8c5a0" stroke="black" stroke-width="2"/>
  
  <!-- Ojos -->
  <circle cx="{cabeza_cx - 12}" cy="{cabeza_cy - 5}" r="4" fill="black"/>
  <circle cx="{cabeza_cx + 12}" cy="{cabeza_cy - 5}" r="4" fill="black"/>
  
  <!-- Boca -->
  <ellipse cx="{cabeza_cx}" cy="{cabeza_cy + 12}" rx="8" ry="4" fill="none" stroke="black" stroke-width="2"/>
  
  <!-- Globo de diálogo -->
  <ellipse cx="{globo_x + globo_ancho//2}" cy="{globo_y + globo_alto//2}" rx="{globo_ancho//2}" ry="{globo_alto//2}" fill="white" stroke="black" stroke-width="2"/>
  
  <!-- Colita del globo -->
  <path d="M {globo_x + 30} {globo_y + globo_alto//2} L {cabeza_cx + cabeza_r + 5} {cabeza_cy - 10} L {globo_x + 30} {globo_y + globo_alto//2 + 15} Z" fill="white" stroke="black" stroke-width="2"/>
  
  <!-- Texto en el globo -->
  <text x="{texto_x}" y="{texto_y}" font-family="Arial, sans-serif" font-size="16" text-anchor="middle" dominant-baseline="middle" fill="black">{texto_seguro}</text>
</svg>'''
    
    # Asegurar que el directorio de salida existe
    dir_salida = os.path.dirname(salida)
    if dir_salida and not os.path.exists(dir_salida):
        os.makedirs(dir_salida)
    
    # Escribir el archivo
    with open(salida, 'w', encoding='utf-8') as f:
        f.write(svg)
    
    return salida
