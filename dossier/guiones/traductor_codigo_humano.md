# traductor_codigo_humano — Traductor: código ↔ lenguaje humano
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (6/6 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir soporte a bucles `for`/`while` en `a_humano` y `a_codigo` + test round-trip 50 snippets.
- Componentes: `detectar.py`..`ronda.py` (existentes), `snippets.jsonl` (nuevo, 50 pares), `test_traductor.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `explicar_bucle(linea: str) -> str`: detecta `for x in y:` → "Para cada x en y:"; `while cond:` → "Mientras cond:".
  2. `generar_bucle(pedido: str) -> str`: si "para cada" → `for x in y:\n    pass`; si "mientras" → `while cond:\n    pass`.
  3. `actualizar_a_humano() -> None`: parchea `explicar` para llamar `explicar_bucle` si detecta bucle.
  4. `actualizar_a_codigo() -> None`: parchea `generar` para llamar `generar_bucle`.
  5. `test_roundtrip() -> bool`: carga `snippets.jsonl` → `ida_y_vuelta` en cada uno → 50/50 True.
- Pruebas: 50/50 round-trip; nuevos bucles cubiertos.
- Criterio de terminado: Backstage "🔄 Traductor" botón "🧪 Round-trip 50" → "50/50 OK"; input "para cada número en lista" → genera `for n in lista:`.
- Riesgos y cómo evitarlos: RAM — snippets 50 ~10 KB; batería — test <0,5 s; sin internet — local.

