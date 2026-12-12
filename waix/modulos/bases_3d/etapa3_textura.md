# Etapa 3 — Texturizado (coordenadas UV)
Texturizar = pegar una imagen 2D sobre una superficie 3D. Cada punto de la superficie recibe coordenadas (u, v) entre 0 y 1.
- Esfera (con n = normal unitaria = (P − centro)/r): u = 0,5 + atan2(n_x, −n_z)/(2π) ; v = 0,5 − asin(n_y)/π.
- Textura: `tex = b3d.damero(256, 8)` (ajedrez 8×8, valores 230 y 40). Leer: `b3d.muestrear(tex, u, v)`.
- Color final = textura × luz: tex · (0,2 + 0,8·max(0, N·L)), con L = b3d.normalizar((−1, 1, −1)).
- Calcula u y v solo donde hay esfera (por ejemplo `u[esf]`), así no hay NaN.
Escena: misma esfera de la etapa 2 (centro (0, 0, 4), r = 1), SIN piso; fondo 255.
