# generador_medios — Generador de medios propio: voz y luego imagen, sin internet
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (6/6 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir caché de voces en `voz.py`, validar SVG generado por `vineta.py` y medir latencia real en Pixel 4 XL.
- Componentes: `voz.py`, `ruta_voz.py`, `vineta.py`, `medir_imagen.py`, `imagen_plan.md`, `espeak-ng`, `cairosvg` (opcional, solo si hay RAM).
- Pasos para el modelo local de 0,5B:
  1. En `voz.py`, añadir `_cache = {}` y `decir_cached(texto, ...)` que usa hash del texto+voz+velocidad como clave; si existe, copia el archivo en vez de regenerar.
  2. En `vineta.py`, añadir `validar_svg(salida) -> bool`: parsea con `xml.etree.ElementTree` y verifica `width`, `height`, `viewBox`.
  3. Crear `bench_voz.py` con `medir_latencia(n=10) -> float`: media de `time.perf_counter()` en `decir_cached`.
  4. En `medir_imagen.py`, añadir `viabilidad_detallada() -> dict` con `mem_disp_mb`, `swap_disp_mb`, `ok_modelo`, `ok_svg`.
  5. Actualizar `imagen_plan.md` con resultados de `bench_voz.py` y `viabilidad_detallada()`.
- Pruebas:
  - `decir_cached('hola', 'test.ogg')` dos veces → segunda < 50 ms (copia), archivo válido.
  - `vineta('test', 'test.svg')` → `validar_svg('test.svg') == True`.
  - `medir_latencia(5)` devuelve float > 0.
  - `viabilidad_detallada()` incluye claves esperadas.
- Criterio de terminado: `waix voz-bench` muestra latencia media; FitoGF usa botón "Voz rápida" en app (chat) que usa `decir_cached` y reproduce al instante.
- Riesgos y cómo evitarlos: Caché crece → límite 50 entradas (LRU simple); `cairosvg` no instalado → `validar_svg` solo XML, sin render.

