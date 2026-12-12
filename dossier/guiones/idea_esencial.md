# idea_esencial — Extraer la idea esencial
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Mejorar `esencia()` para manejar enunciados multilínea y añadir test de compresión real.
- Componentes: `resumen.py`, `pares.py`, `propuesta.py`, `pares_esencia.jsonl`.
- Pasos para el modelo local de 0,5B:
  1. En `esencia()`, dividir por `\\n` y tomar primera línea no vacía como base; extraer verbo/archivo/funcion con regex `^(\\w+)\\s+(\\S+)\\s+(\\w+)`.
  2. Añadir `comprimir(texto, max_palabras=25) -> str`: usa `esencia` y recorta palabras sobrantes manteniendo verbo/archivo/funcion.
  3. En `pares.py`, `guardar` ahora escribe `{'texto': original, 'esencia': comprimir(original)}`.
  4. Crear `test_compresion.py`: carga 50 enunciados reales, verifica que `len(esencia.split()) <= 25` y que verbo/archivo/funcion están presentes.
  5. En `propuesta.py`, `antes_de_intento` usa `comprimir` para tarea y contexto.
- Pruebas:
  - `esencia('crear archivo.py funcion_hola')` → `'crear archivo.py funcion_hola:'`.
  - `comprimir('crear un archivo muy largo llamado archivo.py con una funcion llamada funcion_hola que hace cosas', 10)` → `'crear archivo.py funcion_hola:'` (≤10 palabras).
  - `test_compresion.py` → 100% pasan.
- Criterio de terminado: `waix esencia-test` pasa; FitoGF ve en app (Herramientas → Esencia) campo de texto que al pegar enunciado muestra esencia en tiempo real.
- Riesgos y cómo evitarlos: Regex frágil → fallback a split simple; JSONL crece → rotar cada 1000 líneas en `pares.py`.

