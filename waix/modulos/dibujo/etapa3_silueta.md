# Etapa 3 — La silueta es un conjunto geométrico (manual corto)

Una silueta es una **receta de figuras** de la etapa 2, unidas. Se dibuja **solo el borde exterior**: sin relleno y sin las líneas que quedan adentro donde las piezas se superponen. El contorno exterior va con trazo **grueso**; los detalles, si los hay, con trazo **fino**.

**Recetas** (`silueta_geo.py`):
- personaje = círculo (cabeza) + rectángulo (torso) + rectángulos finos (brazos y piernas)
- casa = cuadrado + triángulo (techo) + rectángulo (chimenea)
- árbol = círculos (copa) + rectángulo (tronco)
- dragón = elipses (cuerpo, cuello, cabeza, patas) + triángulos (ala, cola, cuerno)

**Cómo se dibuja:**
1. Se calcula la unión de las piezas como región.
2. Se tapan los huecos entre piezas.
3. Se traza el borde de esa región con `dibujar_contorno(figs, grosor=5)`.
4. Para ver cómo se arma la silueta, `dibujar_piezas(figs)` muestra cada pieza en fino.

**Diccionario de prediseños:** en `modulos/siluetas`, `siluetas.receta(id)` da las figuras de cada silueta y `siluetas.contorno(id, salida, mods)` la exporta en modo contorno. Las modificaciones (escala, espejo, rotación, proporción, partes, pose y combinar) operan sobre las piezas geométricas. Las versiones rellenas siguen en `png/` y `svg/`.

**Prueba** (`silueta_geo.verificar(img)`), medida sobre los píxeles:
- el contorno es cerrado;
- el interior está vacío (menos del 1 % de tinta);
- no hay líneas internas (tinta lejos del borde exterior por debajo del 2 %);
- el contorno es grueso (al menos 4 px).

Examen: `python etapas.py examen 3`. Requiere la etapa 2 aprobada.
