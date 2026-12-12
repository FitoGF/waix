# practica_python_suma_lista — Práctica (python): sumar una lista y devolver el total
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir soporte a iterables genéricos y prueba de regresión con 20 casos edge-case.
- Componentes: `suma.py` (existente), `test_suma.py` (nuevo), `casos_suma.jsonl` (nuevo, 20 líneas).
- Pasos para el modelo local de 0,5B:
  1. `es_iterable(obj) -> bool`: `hasattr(obj, '__iter__')` y no `str`.
  2. `suma(nums) -> float`: si no `es_iterable` → `TypeError`; `total=0.0; for n in nums: total+=n`; return `total`.
  3. `test_casos() -> bool`: carga `casos_suma.jsonl` (lista, tupla, range, generador, vacío, negativos, floats) y compara.
  4. `test_error_tipo() -> bool`: pasa `123`, `"hola"` → espera `TypeError`.
  5. `benchmark() -> float`: `suma(range(10000))` mide ms.
- Pruebas: 20/20 casos OK; `TypeError` en 2/2; bench <30 ms.
- Criterio de terminado: Botón "➕ Suma lista" en Backstage acepta input JSON `[1,2,3]` → muestra "6"; botón "🧪 Test" muestra "20/20".
- Riesgos y cómo evitarlos: RAM — generadores no materializan; batería — bench opcional; sin internet — local.

