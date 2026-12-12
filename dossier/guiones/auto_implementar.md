# auto_implementar — Implementar solo lo aprobado
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (8/8 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir validación de firma de funciones (type hints) antes de aplicar y diff visual en app.
- Componentes: `implementar.py` (existente), `py_compile`, `ast`, `difflib`, app Backstage.
- Pasos para el modelo local de 0,5B:
  1. Añadir `validar_firmas(origen, destino) -> list[str]`: parsea ambos con `ast`; compara `def nombre(args)` → devuelve lista de discrepancias (args, defaults, type hints).
  2. Modificar `aplicar`: llama `validar_firmas`; si hay diffs, añade a `plan` campo `'firmas_ok': False` y lista diffs; no aplica sin confirmación extra.
  3. Añadir `diff_visual(origen, destino) -> str`: `difflib.unified_diff` líneas; devuelve string con `+/-`.
  4. En `waix-api.py` (copia): `POST /api/implementar/diff` con `slug` → devuelve diff visual.
  5. En `index.html` (Backstage): botón "Ver diff" antes de "Aplicar"; muestra modal con diff coloreado.
- Pruebas:
  - `validar_firmas` detecta cambio de `def f(a:int)` a `def f(a:str)` → diff en lista.
  - `aplicar` con `firmas_ok=False` → no copia, devuelve `{'ok':False,'diff':...}`.
  - `diff_visual` produce formato unified diff correcto.
  - API `/diff` devuelve JSON con `diff`.
- Criterio de terminado: FitoGF en Backstage ve "Cambios pendientes" → "Ver diff" → modal con cambios; "Aplicar" solo si firma compatible o fuerza.
- Riesgos y cómo evitarlos: `ast` puede fallar en código inválido → `try/except`; diff grande → truncar a 200 líneas; todo offline.

