# Etapa 2 — Luz y sombra sobre objetos
Se lanza un rayo por píxel desde la cámara: `D = b3d.rayos(160, 160, 100, (80, 80))` (alto×ancho×3).
- Choques: `ts = b3d.choque_esfera(origen, D, centro, r)` y `tp = b3d.choque_plano_y(origen, D, y0)`; np.inf = no choca. Gana el más cercano (t menor).
- Normal de la esfera en el punto P = D·t: `N = b3d.normalizar(P - centro)` (usa `np.where(esfera, ts, 0)` para no multiplicar por inf).
- Luz difusa (Lambert): brillo = max(0, N·L), con L la dirección HACIA la luz, normalizada. Ambiente: un mínimo para que la cara oscura no quede negra.
- Sombra proyectada: desde el punto del piso se lanza un rayo hacia L; si choca con la esfera, ese punto está en sombra.
Escena del ejercicio: esfera centro (0, 0, 4) r = 1; piso y = −1; L = b3d.normalizar((−1, 1, −1)).
Valores: fondo 255; esfera 255·(0,1 + 0,9·max(0, N·L)); piso con luz 200; piso en sombra 90.
