# bases_3d — Bases 3D por etapas (antes del avatar 3D)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (7/7 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir etapa 8 (animación esquelética con skinning) y etapa 9 (física de tela simple) usando numpy/Pillow, RAM ≤200 MB.
- Componentes: `b1_cubo.py`...`b7_animacion.py`, `b4_esqueleto.json`, `numpy`, `Pillow`.
- Pasos para el modelo local de 0,5B:
  1. Crear `b8_skinning.py`: `pesos_vertices(vertices, huesos) -> np.array (V, H)` distancia inversa normalizada; `deformar(vertices, pesos, poses) -> new_vertices` (linear blend skinning).
  2. Crear `b8_test.py`: carga `b4_esqueleto.json`, genera malla cilindro por hueso, aplica `pesos_vertices`, anima con `interpolar` de `b7` → guarda frames PNG.
  3. Crear `b9_tela.py`: `tela_grid(w, h, paso) -> (verts, tris)`; `paso_tela(verts, tris, dt, gravedad, viento)` verlet integration (pos, prev_pos).
  4. Crear `b9_test.py`: tela 20x20, fija borde superior, aplica viento variable → guarda video frames.
  4. Actualizar `notas_etapa8.md` y `notas_etapa9.md` con 3 líneas cada una.
- Pruebas:
  - `pesos_vertices` suma por vértice ≈1.0.
  - `deformar` con pose identidad → vértices iguales.
  - `b8_test.py` genera 30 frames PNG sin error.
  - `paso_tela` conserva longitud resortes ±1%.
  - `b9_test.py` genera 60 frames.
- Criterio de terminado: FitoGF en app (panel "Bases 3D") ve botones "Ver etapa 8" y "Ver etapa 9" que reproducen GIFs generados; RAM pico <200 MB (check en `mem_libre_mb`).
- Riesgos y cómo evitarlos: `numpy` arrays grandes → `float32`; `Pillow` para PNG no video; limpiar arrays intermedios (`del`); ejecutar en `cron` nocturno, no en app.

