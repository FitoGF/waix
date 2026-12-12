# practica_funcion_comando — Práctica: el nombre de la función es el del enunciado (no py)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Linter que prohíba definir funciones llamadas `py`, `len`, `sum`, `print`, `input`, `open`; auto-fix renombra a `py_cmd`, `mi_len`, etc.
- Componentes: `util.py` (ejemplo), `linter_builtins.py`, `app/lint.py`.
- Pasos para el modelo local de 0,5B:
  1. `BUILTINS = {'py','len','sum','print','input','open','max','min','abs','round'}`.
  2. Función `detectar_builtin_override(codigo) -> list[tuple[linea, nombre]]` con `ast` visitando `FunctionDef`.
  3. Función `auto_fix(codigo)` que renombra `def len(...)` → `def mi_len(...)` y actualiza llamadas internas.
  4. Integrar en `app/lint.py`: botón "Revisar builtins" muestra avisos y botón "Corregir".
  5. Test: 5 overrides → 5 detectados, auto-fix compila y pasa tests.
- Pruebas: `detectar_builtin_override("def len(x): return len(x)")` → `[(1, 'len')]`; `auto_fix` → `"def mi_len(x): return len(x)"`.
- Criterio de terminado: Botón "Revisar builtins" en la app detecta y corrige en <1 s; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → `ast` ligero; batería → solo bajo demanda; sin internet → local.

