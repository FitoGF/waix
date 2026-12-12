# pedidos_a_proyecto — Pedidos a proyecto
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Mejorar `es_tarea` con ML ligero (keywords + heurísticas) y añadir test de falsos positivos/negativos.
- Componentes: `tareas.py`, `respuesta.py`, `hook.py`, `agent()`, `colmena`.
- Pasos para el modelo local de 0,5B:
  1. En `tareas.py`, `es_tarea(texto)` usa lista `PALABRAS_TRABAJO = ['crear', 'programar', 'arreglar', 'instalar', 'configurar', 'escribir', 'hacer', 'implementar', 'corregir', 'optimizar']` + regex `^(crea|haz|arregla|programa|escribe)`.
  2. Añadir `confianza(texto) -> float`: 0.0-1.0 basado en matches.
  3. En `respuesta.py`, `mensaje(n)` incluye `confianza` y tiempo estimado (`n * 30s`).
  4. Crear `test_tareas.py`: 50 textos (25 tareas, 25 charla) → precision/recall > 0.85.
  5. En `hook.py`, si `confianza < 0.5` → trata como charla local, no crea proyecto.
- Pruebas:
  - `es_tarea('crea un archivo')` → `True`, `confianza > 0.7`.
  - `es_tarea('hola, qué tal')` → `False`, `confianza < 0.3`.
  - `test_tareas.py` → métricas impresas.
  - `hook.py` no crea proyecto para charla.
- Criterio de terminado: `waix test-tareas` muestra precision/recall; FitoGF ve en app (Chat) que pedidos vagos ("ayuda") responden con pregunta clarificadora, no crean proyecto.
- Riesgos y cómo evitarlos: Falsos positivos → umbral 0.5 conservador; `colmena` prioritario → `hook.py` chequea `es_colmena(texto)` primero.

