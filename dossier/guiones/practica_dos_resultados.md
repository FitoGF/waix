# practica_dos_resultados — Práctica: dos tareas, dos líneas, sin None
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (2/2 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Linter estático que detecte `print(f())` donde `f` ya imprime (devuelve `None`) y sugiera separar en dos líneas.
- Componentes: `dos.py`, `dos2.py` (ejemplos), `linter_dos.py`, `app/lint.py` (integración), `tests/test_linter.py`.
- Pasos para el modelo local de 0,5B:
  1. Función `detectar_print_none(codigo: str) -> list[int]` que usa `ast` para encontrar `Call(func=Name(id='print'), args=[Call(...)])` donde la llamada interna no tiene `return` en su definición.
  2. Heurística simple: si la función llamada termina en `print(...)` y no tiene `return`, marcar línea.
  3. Función `sugerir_fix(codigo, lineas)` que devuelve código corregido con dos `print` separados.
  4. Integrar en `app/lint.py`: botón "Revisar dobles" en editor que muestra avisos.
  5. Test: 10 casos (5 positivos, 5 negativos) → 0 falsos positivos, 0 falsos negativos.
- Pruebas: `detectar_print_none("print(saludar())")` donde `saludar` imprime → `[1]`; `print(suma(1,2))` donde `suma` retorna → `[]`.
- Criterio de terminado: Botón "Revisar dobles" en la app detecta el patrón en <1 s; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → `ast` ligero; batería → solo bajo demanda; sin internet → todo local.

