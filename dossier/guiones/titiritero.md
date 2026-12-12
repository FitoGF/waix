# titiritero — Titiritero: hablar con chips y programas (Maestría nivel 2)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (8/8 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir test de regresión para peldaños 1-6 y documentación de desbloqueo 7-8 en `README_titiritero.md`.
- Componentes: `bits_bytes.py`..`adb_consulta.py` (existentes), `test_titiritero.py` (nuevo), `README_titiritero.md` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `test_peldaño1() -> bool`: `a_bin(255,8)=='11111111'`, `de_hex('ff')==255`.
  2. `test_peldaño2() -> bool`: `empaquetar(0x01020304,4,'little')==b'\x04\x03\x02\x01'`.
  3. `test_peldaño3() -> bool`: `CPU().load(0x10); CPU().add(); ...` secuencia conocida.
  4. `test_peldaño4_5_6() -> bool`: `leer_proc('version')` no vacío; `Bus` write/read round-trip; `adb_consulta` valida plantillas.
  5. `generar_readme() -> str`: markdown con estado peldaños 7-8 (bloqueados), requisitos desbloqueo.
- Pruebas: 4/4 test peldaños pasan; README generado.
- Criterio de terminado: Backstage "🤖 Titiritero" botón "🧪 Test 1-6" → "4/4 OK"; botón "📄 README" abre markdown.
- Riesgos y cómo evitarlos: RAM — tests ligeros; batería — test <1 s; sin internet — local; peldaños 7-8 no se ejecutan.

