# practica_empezar_con_codigo — Práctica: entregar el programa directo, sin plan ni texto antes
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Hook de pre-commit que rechace archivos que no empiecen con código (regex `^\s*(def|class|import|#|$)`); integrar en CI local.
- Componentes: `saludo.py` (ejemplo), `.pre-commit-config.yaml`, `hooks/start_with_code.py`, `app/lint.py`.
- Pasos para el modelo local de 0,5B:
  1. Hook `start_with_code.py`: lee archivo, `lines = [l for l in f if l.strip()]`; si `lines` y no `re.match(r'^(def|class|import|#)', lines[0])`: exit 1.
  2. Añadir a `.pre-commit-config.yaml` con `id: start-with-code`, `entry: python hooks/start_with_code.py`.
  3. Integrar botón "Validar inicio" en `app/lint.py` que corre el hook sobre archivo actual.
  4. Test: `saludo.py` ok; `plan.json` (empieza con `{`) → reject; archivo vacío → ok.
  4. Test de regresión: 100 archivos proyecto → 0 falsos positivos.
- Pruebas: Hook sobre `saludo.py` → exit 0; sobre `{ "plan": 1 }` → exit 1, mensaje "Archivo debe empezar con código".
- Criterio de terminado: Botón "Validar inicio" en la app muestra ✓/✗ en <200 ms; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → hook <1 MB; batería → solo al guardar; sin internet → local.

