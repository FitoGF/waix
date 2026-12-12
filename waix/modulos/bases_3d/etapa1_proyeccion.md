# Etapa 1 — Dibujo 3D: proyección y primitivas
Un punto 3D (x, y, z) se ve en la pantalla dividiendo por la distancia z (perspectiva): lo lejano se ve más chico.
- Cámara en el origen mirando hacia +z; y hacia arriba. Fórmula: u = cx + f·x/z ; v = cy − f·y/z (el signo menos porque en la imagen v crece hacia abajo).
- Primitiva: `b3d.cubo(2)` devuelve (vértices 8×3, aristas 12, caras 12 triángulos).
- Rotar: `b3d.rot_x(grados)`, `rot_y`, `rot_z` (matrices 3×3). Combinar: `R = b3d.rot_x(20) @ b3d.rot_y(30)` (primero Y, después X).
- Mover delante de la cámara: `b3d.transformar(V, R, (0, 0, 5))`.
- Dibujar: `img = b3d.lienzo(160, 160)`; `b3d.linea(img, a, b, 2)`; `b3d.guardar(img, 'x.png')`.
Ejercicio: escribe TU función `proyectar(p, f=100, cx=80, cy=80)` (p es N×3, devuelve N×2) y úsala.
