# Etapa 1 — Trazos (manual corto)

Antes de dibujar figuras hay que dominar la línea. Un trazo es una polilínea con un grosor en cada punto. El lienzo es `trazos.lienzo(200, 200)`: 255 es papel y 0 es tinta.

| Concepto | Cómo se hace (`trazos.py`) | Cómo se mide (`medidor.py`) |
|---|---|---|
| Línea **fina** vs **gruesa** | `linea(img, a, b, grosor)`: fino ≤ 3 px, grueso ≥ 5 px | `grosor(img)` (±1 px), `clase(g)` → fino / medio / grueso |
| Recta | `linea(img, (x0,y0), (x1,y1), g)` | 1 tramo y no cerrada |
| Curva | `curva(img, [p0, p1, p2, p3], g)` (Bézier cúbica) o `bezier_puntos(...)` | se aleja de la recta entre los extremos |
| **Presión variable** | `trazo_presion(img, pts, g_ini, g_max, g_fin)`: el grosor crece y después decrece | `grosor_en(img, x, y)` al principio, en el medio y al final |
| **Puntas afinadas** | `trazo_presion(..., g_ini=1, g_fin=1)` | grosor en las puntas ≤ 2 px |
| Continuo vs **cortado** | `polilinea(...)` vs `trazo_cortado(img, pts, g, largo, hueco)` | `n_tramos(img)`: 1 = continuo, más de 1 = cortado |
| **Contorno** vs **línea interna** | `contorno(img, pts, g)` (cerrado) vs una línea abierta adentro | `es_cerrado(img)`, `lineas_internas(img)` |

Regla: primero el trazo grueso, que da la forma, y después el fino, que agrega detalle. Toda prueba se verifica midiendo los píxeles, no leyendo el código.

Ejercicio tipo: dibujar una línea de 6 px en `e.png`, y comprobar que `medidor.grosor(medidor.cargar('e.png'))` da 6 ± 1.

Examen: `python etapas.py examen 1`. Hay que aprobarlo para desbloquear la etapa 2.
