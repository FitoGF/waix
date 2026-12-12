# Plan: dibujo por etapas (Waix)

Las «capas» son **etapas de aprendizaje**, no pasadas de difusión. Waix dibuja con su propio código (numpy, Pillow y SVG); la difusión queda como una herramienta aparte. Cada etapa tiene manual, módulo, ejercicios y examen medido sobre los píxeles. Una etapa se desbloquea solo si se aprobó la anterior (`etapas.py`, estado en `~/waix/work/dibujo_etapas/estado.json`).

| Etapa | Tema | Módulo | Estado |
|---|---|---|---|
| 1 | Trazos: fino/grueso, recta, curva Bézier, presión, puntas, continuo/cortado, contorno/línea interna | trazos.py + medidor.py | hecha |
| 2 | Geometría en contorno: punto, línea, ángulo, círculo, elipse, triángulo, cuadrado, rectángulo, polígonos y arcos; transformaciones, proporción y unión | geometria.py | hecha |
| 3 | Silueta como conjunto geométrico: receta de figuras y solo el borde exterior | silueta_geo.py + siluetas (modo contorno) | hecha |
| 4 | Línea interna y detalle: trazo fino dentro del contorno (ojos, ventanas, pliegues) | — | por hacer |
| 5 | Valores y sombras: zonas de gris o tramado según una luz | — | por hacer |
| 6 | Color plano: relleno por regiones cerradas | — | por hacer |
| 7 | Luces: brillos y reflejos | — | por hacer |
| 8 | Texto: globos y rotulado | — | por hacer |

Las etapas 4 a 8 todavía no se hacen: cada una necesitará su manual, su módulo, sus ejercicios y un examen que requiera aprobar la anterior.
