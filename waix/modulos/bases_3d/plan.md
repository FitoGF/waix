# Plan: bases 3D por etapas (Waix)

<!-- modulo: bases_3d
palabras_clave: 3d, bases 3d, proyeccion, perspectiva, cubo, luz, sombra, lambert, textura, uv, damero, anatomia, esqueleto, canon, particulas, fluido, difusion, gravedad, rebote, animacion, interpolar, suavizar, avatar
descripcion: Ruta de 7 etapas (dibujo 3D, luz y sombra, textura, anatomía, partículas y fluidos, gravedad, animación) que hay que aprobar antes de retomar avatar_3d.
-->

Pedido del usuario (11/11 07:09): avatar_3d es para más adelante; antes Waix aprende las bases, en orden. Todo se hace con numpy y Pillow, sin internet ni GPU, con lienzos chicos (160×160) y un cuadro por vez (memoria modular: el corrector mide la RAM y corta en 200 MB).

Cada etapa = manual corto (`etapaN_*.md`) + un ejercicio corregido midiendo píxeles o números (`ejercicios.py`). Una etapa se desbloquea solo si se aprobó la anterior (estado en `estado_bases3d.json`, en la carpeta del proyecto). Herramientas comunes en `b3d.py`.

| Etapa | Tema | Archivo | Qué se mide |
|---|---|---|---|
| 1 | Dibujo 3D: proyección en perspectiva y primitivas | b1_cubo.py | los 8 vértices proyectados (±1 px) y las 12 aristas |
| 2 | Luz y sombra sobre objetos | b2_luz.py | sombreado Lambert de la esfera y la sombra en el piso |
| 3 | Texturizado (coordenadas UV) | b3_textura.py | damero envuelto en la esfera |
| 4 | Anatomía (canon de 8 cabezas) | b4_esqueleto.py | proporciones y simetría de las articulaciones |
| 5 | Física de partículas y fluidos | b5_fisica.py | paso de partículas con arrastre y difusión que conserva la masa |
| 6 | Gravedad | b6_gravedad.py | tiempo de caída, rebote y alcance de un tiro |
| 7 | Animación | b7_animacion.py | interpolación entre claves, suavizado y 24 cuadros |

Al aprobar las 7 etapas, el mentor o el usuario pueden reactivar `avatar_3d` (está `pausado` y depende de `bases_3d`). Nada lo reactiva solo.
