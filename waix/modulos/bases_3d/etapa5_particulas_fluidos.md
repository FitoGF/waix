# Etapa 5 — Física de partículas y fluidos
Partículas: cada una tiene posición y velocidad (arrays N×2). Un paso de tiempo dt (Euler semi-implícito):
1) primero la velocidad: vel = vel · (1 − arrastre·dt) (el aire la frena); 2) después la posición: pos = pos + vel·dt.
Fluido simple (difusión de tinta en una grilla): cada celda se acerca al promedio de sus 4 vecinas.
- c_nueva = c + k · (arriba + abajo + izquierda + derecha − 4·c), con k ≤ 0,25 para que sea estable.
- Bordes cerrados (la tinta no se escapa): rellena el borde copiando la celda vecina, `np.pad(c, 1, mode='edge')`. Así la masa total (c.sum()) no cambia.
- Todo con numpy (sin bucles por celda) y grillas chicas (64×64).
Guarda el resultado como imagen: 255·(1 − c/c.max()) → tinta oscura donde hay más concentración.
