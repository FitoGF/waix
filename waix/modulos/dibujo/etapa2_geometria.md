# Etapa 2 — Geometría (manual corto)

Todo dibujo se arma con figuras simples. En esta etapa las figuras se dibujan **solo en contorno, sin relleno**.

- **Figuras** (`geometria.py`):
  - `punto`, `segmento`, `angulo(vertice, a1, a2)`
  - `circulo(cx, cy, r)`, `elipse(cx, cy, rx, ry, rot)`
  - `triangulo(a, b, c)`, `cuadrado(x, y, lado)`, `rectangulo(x, y, ancho, alto)`
  - `poligono(pts)`, `poligono_regular(cx, cy, r, lados)`, `arco(cx, cy, r, a_ini, a_fin)`
- **Dibujar:** `dibujar(img, figura, grosor)` traza el borde y nunca rellena.
- **Transformaciones:** `trasladar(f, dx, dy)`, `escalar(f, sx, sy)`, `rotar(f, grados)`, `espejo(f)` y `proporcion(f, ancho/alto)`. Devuelven una figura nueva.
- **Unión / superposición:**
  - `dibujar` una figura sobre otra deja las líneas que se cruzan adentro (superposición).
  - `union_contorno(img, [f1, f2], g)` traza solo el borde exterior de la unión.
- **Verificar por píxeles:**
  - `verificar_circulo(img, cx, cy, r)`: la tinta está a distancia r, cubre los 360° y el centro queda vacío.
  - `reconocer(img)` devuelve círculo, elipse, triángulo, cuadrado, rectángulo, polígono o abierta.
  - `medidor.interior_vacio(img)` comprueba que no haya relleno.

Ejercicio tipo: dibujar un círculo de radio 40 en (100, 100) con grosor 3. `verificar_circulo` debe dar True y `reconocer` debe dar «circulo».

Examen: `python etapas.py examen 2`. Requiere la etapa 1 aprobada.
