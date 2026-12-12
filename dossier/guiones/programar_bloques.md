# programar_bloques — Programar con bloques
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (10/10 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir serialización binaria compacta (msgpack) para pares.jsonl y test de round-trip 10k bloques.
- Componentes: `bloques.py`, `validar.py`, `registro.py`, `racha.py`, `contador.py`, `oracion.py` (existentes), `msgpack_pairs.py` (nuevo), `test_bloques.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `a_bin(lista_bloques: list) -> bytes`: `msgpack.packb(lista_bloques, use_bin_type=True)`.
  2. `de_bin(data: bytes) -> list`: `msgpack.unpackb(data, raw=False)`.
  3. `test_roundtrip() -> bool`: genera 10k bloques aleatorios → `de_bin(a_bin(x)) == x`.
  4. `test_tamano() -> bool`: `len(a_bin(10k)) < 500 KB`.
  5. `benchmark() -> float`: mide ms serialización+deserialización 10k.
- Pruebas: round-trip 10k OK; tamaño <500 KB; bench <200 ms.
- Criterio de terminado: Botón "📦 MsgPack test" en Backstage muestra "10k OK, 412 KB, 87 ms".
- Riesgos y cómo evitarlos: RAM — 10k bloques ~2 MB temporal; msgpack pure-Python (msgpack-python) ya en deps; batería — bench opcional; sin internet — local.

