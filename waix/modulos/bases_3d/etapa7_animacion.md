# Etapa 7 — Animación
Animar = cambiar un valor con el tiempo y guardar un cuadro por instante.
- Claves (keyframes): lista de (t, valor). Entre dos claves se interpola en línea recta: v0 + (v1 − v0)·(t − t0)/(t1 − t0). Antes de la primera clave vale la primera; después de la última, la última.
- Suavizado (ease-in-out): s(x) = 3x² − 2x³ para x entre 0 y 1: arranca y frena despacio (s(0) = 0, s(0,5) = 0,5, s(1) = 1).
- Cuadros: dibuja y guarda UNO por vez (no guardes todos en una lista: memoria modular). Carpeta con `os.makedirs(..., exist_ok=True)`.
- Reusa lo de la etapa 1: cubo, rotación y proyección (lienzo 120×120, f = 70, centro (60, 60), cubo a z = 5).
