# practica_emergencia_py_max — Práctica (python): máximo de una lista
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir `maximo_iterable` que acepte generadores sin consumir memoria; test de estrés 10⁷ números.
- Componentes: `maximo.py`, `tests/test_maximo.py`.
- Pasos para el modelo local de 0,5B:
  1. Función `maximo_iterable(it)` que itera con `for v in it:` y mantiene `max_val`, retorna `None` si vacío.
  2. Mantener `maximo(nums)` delegando a `maximo_iterable(nums)`.
  3. Test: `maximo_iterable(range(10_000_000))` → `9999999`, RAM <5 MB.
  4. Test: `maximo_iterable(x for x in [] if False)` → `None`.
  5. Benchmark: 10⁷ ints en <1 s.
- Pruebas: `maximo([3,1,4])` → `4`; `maximo([])` → `None`; `maximo_iterable(range(100))` → `99`.
- Criterio de terminado: Función usada en otros proyectos (p. ej. estadísticas) sin OOM; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → iterador perezoso; batería → algoritmo O(n) simple; sin internet → puro Python.

