# pasos_validos — Arreglar pasos vacíos 'proyecto ?'
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (2/2 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir validador de pasos recursivo (sub-pasos) y test de limpieza en proyectos reales.
- Componentes: `validar.py`, `proyectos.py`, `bin/proyectos.py`.
- Pasos para el modelo local de 0,5B:
  1. En `validar.py`, `paso_ok(p)` ahora verifica `subpasos` recursivamente si existe.
  2. Añadir `limpiar_profundo(pasos) -> list`: aplica `limpiar` a cada nivel.
  4. Crear `test_validar.py`: proyecto con 3 niveles de anidación, algunos vacíos → `limpiar_profundo` deja solo válidos.
  5. En `proyectos.py`, `intento()` usa `validar.limpiar_profundo` antes de iterar.
- Pruebas:
  - `paso_ok({'tarea': '?', 'subpasos': [{'tarea': 'ok'}]})` → `False` (padre inválido).
  - `limpiar_profundo([{'tarea': '?'}, {'tarea': 'a', 'subpasos': [{'tarea': '?'}, {'tarea': 'b'}]}])` → `[{'tarea': 'a', 'subpasos': [{'tarea': 'b'}]}]`.
  - `test_validar.py` → pass.
- Criterio de terminado: `waix validar-pasos proyecto_x` muestra árbol limpio; FitoGF ve en app (Proyectos → Detalle) icono ⚠️ en pasos vacíos y botón "Limpiar pasos".
- Riesgos y cómo evitarlos: Recursión profunda → límite 10 niveles; `proyectos.py` modificado → test de regresión obligatorio.

