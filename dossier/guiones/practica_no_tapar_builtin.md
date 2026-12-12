# practica_no_tapar_builtin — Práctica: no usar len/sum como nombre propio
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (2/2 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Extender linter de `practica_funcion_comando` a variables (assignments) y parámetros; auto-fix renombra `len=0` → `len_=0`.
- Componentes: `contar.py`, `total.py` (ejemplos), `linter_builtins.py` (ampliado), `app/lint.py`.
- Pasos para el modelo local de 0,5B:
  1. En `linter_builtins.py`, visitar `Assign(targets=[Name(id=n)])` y `arguments.args` para detectar `n in BUILTINS`.
  2. Auto-fix: `len` → `len_`, `sum` → `sum_`, etc. (sufijo `_`).
  3. Test: `contar.py` con `len = 0` → detecta variable; `total.py` con `def total(sum):` → detecta parámetro.
  4. Integrar en botón "Revisar builtins" (ya existe) unificado.
  5. Test de regresión: 136 proyectos → 0 builtins tapados tras auto-fix.
- Pruebas: `detectar("len=5")` → `[(1,'len','var')]`; `auto_fix` → `"len_=5"`.
- Criterio de terminado: Botón unificado corrige funciones, variables y parámetros; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → `ast` ligero; batería → solo bajo demanda; sin internet → local.

