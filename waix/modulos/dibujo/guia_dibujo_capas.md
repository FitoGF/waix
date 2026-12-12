# Guía corta: dibujar por etapas («como hormiga»)

**Corrección del usuario (10/11/2026):** las «capas» no son pasadas de difusión, sino **etapas de aprendizaje**. Primero se aprenden los trazos finos y gruesos y después la geometría. Recién entonces se entiende qué es una silueta: un conjunto geométrico que se dibuja **sin relleno, solo con su borde**.

Waix dibuja con su propio código (numpy, Pillow y SVG, en `~/waix/modulos/dibujo/`). La difusión (`capas.py`, `img3.py`) queda como una herramienta aparte. Cada etapa tiene manual, módulo, ejercicios y examen medido sobre los píxeles, y solo se desbloquea al aprobar la anterior (`python etapas.py examen <n>`). El proyecto de práctica es `dibujo_por_etapas`.

## Las etapas, en orden

| # | Etapa | Qué se aprende | Módulo | Prueba (sobre los píxeles) | Estado |
|---|-------|----------------|--------|----------------------------|--------|
| 1 | **Trazos** | Fino vs grueso; recta; curva (Bézier); presión variable; puntas afinadas; continuo vs cortado; contorno vs línea interna | `trazos.py`, `medidor.py` | El grosor de N px se mide con ±1 px; distingue fino de grueso; cuenta tramos; detecta contornos cerrados | hecha |
| 2 | **Geometría** | Punto, línea, ángulo, círculo, elipse, triángulo, cuadrado, rectángulo, polígonos y arcos; escala, rotación, espejo, traslación; proporción; unión y superposición. **Solo contorno** | `geometria.py` | Un círculo de radio r en (x, y) se verifica por píxeles; reconoce figuras transformadas; el interior queda vacío | hecha |
| 3 | **Silueta = conjunto geométrico** | Recetas de figuras (personaje = círculo + rectángulos; casa = cuadrado + triángulo; árbol = círculos + rectángulo; dragón = elipses + triángulos). Se dibuja solo el **borde exterior de la unión**, grueso, sin relleno y sin las líneas internas de las piezas superpuestas | `silueta_geo.py` y `siluetas.py contorno` | El contorno es cerrado, el interior está vacío, no hay líneas internas y el contorno es grueso | hecha |
| 4 | Línea interna y detalle | Trazo fino dentro del contorno (ojos, ventanas, pliegues) | — | — | por hacer |
| 5 | Valores y sombras | Zonas de gris o tramado según una luz (notan, claroscuro) | — | — | por hacer |
| 6 | Color plano | Un color por región cerrada | — | — | por hacer |
| 7 | Luces | Brillos y reflejos | — | — | por hacer |
| 8 | Texto | Globos y rotulado | — | — | por hacer |

**Reglas prácticas:**
- El contorno exterior va con trazo grueso y el detalle con trazo fino.
- Si la silueta no se entiende con solo su borde, hay que rehacer las figuras o la pose.
- Toda prueba se mide sobre la imagen guardada, nunca sobre el código.

## El diccionario de siluetas en modo contorno
- `~/waix/modulos/siluetas/siluetas.json` guarda en cada silueta su `receta`: las piezas y su figura (elipse, círculo, triángulo, cuadrilátero, rectángulo de línea gruesa).
- Formas de uso:
  - `siluetas.receta(id)` devuelve la receta;
  - `siluetas.contorno(id, salida, mods)` exporta en modo contorno;
  - `python siluetas.py contorno <id> <salida.png> [mods]` hace lo mismo desde la terminal.
- Los archivos de contorno están en `png_contorno/` y `svg_contorno/`. Las rellenas siguen en `png/` y `svg/`, sin cambios.
- Las copias con modificaciones operan sobre las piezas geométricas antes de unirlas: escala, espejo, rotación, proporción, partes, pose y combinar.

## Herramienta aparte: viñeta con difusión (`capas.py`)
Sigue disponible como herramienta opcional y no es la predeterminada:
- B/N por difusión, más entintado, valores, color plano por regiones, sombras y globo.
- Capa 0 opcional con una silueta.
- Ya no se considera «aprender a dibujar».

## Fuentes (licencia libre)
Consultadas el 10/11/2026 para la primera versión:
- Lapicista y proceso de miniaturas, layout y lápiz: https://en.wikipedia.org/wiki/Penciller
- Entintador (contorno grueso, detalle fino, tramado): https://en.wikipedia.org/wiki/Inker y https://es.wikipedia.org/wiki/Entintador
- Colorista: https://en.wikipedia.org/wiki/Colorist
- Rotulista: https://en.wikipedia.org/wiki/Letterer
- Globos de diálogo: https://en.wikipedia.org/wiki/Speech_balloon y https://es.wikipedia.org/wiki/Bocadillo_(historieta)
- Boceto: https://en.wikipedia.org/wiki/Sketch_(drawing)
- Dibujo a línea: https://en.wikipedia.org/wiki/Line_art
- Tramado: https://en.wikipedia.org/wiki/Hatching
- Notan: https://en.wikipedia.org/wiki/Notan
- Claroscuro: https://en.wikipedia.org/wiki/Chiaroscuro
- Silueta: https://en.wikipedia.org/wiki/Silhouette
- Cel shading: https://en.wikipedia.org/wiki/Cel_shading
- Scott McCloud, *Making Comics* (2006): https://en.wikipedia.org/wiki/Making_Comics

Referencias de las etapas 1 a 3 (no se volvieron a consultar en línea para esta versión):
- Curva de Bézier: https://en.wikipedia.org/wiki/B%C3%A9zier_curve
- Dibujo de contorno: https://en.wikipedia.org/wiki/Contour_drawing
- Formas geométricas: https://en.wikipedia.org/wiki/Shape
- Unión de figuras (geometría constructiva): https://en.wikipedia.org/wiki/Constructive_solid_geometry
- Transformaciones geométricas: https://en.wikipedia.org/wiki/Geometric_transformation
