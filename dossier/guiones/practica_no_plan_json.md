# practica_no_plan_json — Práctica: guardar código, no un plan JSON
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Validador que rechace archivos `.py` cuyo primer token no sea código (detecta `^{` o `^\[`); hook pre-commit.
- Componentes: `hola.py` (ejemplo), `validador_no_plan.py`, `.pre-commit-config.yaml`.
- Pasos para el modelo local de 0,5B:
  1. Función `es_plan_json(contenido: str) -> bool`: `stripped = contenido.lstrip(); return stripped.startswith('{') or stripped.startswith('[')`.
  2. Hook `validador_no_plan.py` recorre `*.py` staged, si `es_plan_json` → exit 1 con mensaje "Archivo parece plan JSON, no código".
  3. Añadir hook en pre-commit.
  4. Test: `hola.py` ok; `plan.py` con `{"paso":1}` → reject.
  5. Test de regresión: 0 falsos positivos en proyecto real.
- Pruebas: `es_plan_json("def hola(): pass")` → `False`; `es_plan_json('{"plan":1}')` → `True`.
- Criterio de terminado: Hook bloquea commits con planes JSON; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → trivial; batería → solo en commit; sin internet → local.

