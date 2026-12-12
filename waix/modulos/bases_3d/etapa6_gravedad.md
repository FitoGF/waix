# Etapa 6 — Gravedad
La gravedad acelera hacia abajo: g = 9,8 m/s². Simulación por pasos chicos dt (Euler semi-implícito):
v = v − g·dt ; y = y + v·dt ; t = t + dt.
- Piso en y = 0: si y < 0, el objeto rebota: y = 0 y v = −v·e (e = coeficiente de restitución entre 0 y 1). Con e = 0 se queda en el piso.
- La altura después de cada rebote es e² × la anterior (desde 10 m con e = 0,8 → 6,4 m). Nunca gana energía.
- Tiro oblicuo: vx = v0·cos(a), vy = v0·sin(a); x avanza con vx constante; vy pierde g·dt en cada paso. Alcance teórico = v0²·sin(2a)/g.
- Comprobación: desde 10 m sin velocidad inicial tarda √(2·10/9,8) ≈ 1,43 s en llegar al piso.
