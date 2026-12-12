# verificar_acciones — Verificar mis propias acciones
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir verificación de hash de archivo (sha256) y test de falsos positivos/negativos.
- Componentes: `verificar.py` (existente), `test_verificar.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `hash_archivo(ruta: str) -> str`: `hashlib.sha256(open(ruta,'rb').read()).hexdigest()`.
  2. `archivo_hash(ruta: str, esperado: str) -> (bool,str)`: compara hash.
  3. `test_hash() -> bool`: archivo conocido → hash correcto; archivo modificado → False.
  4. `test_falsos() -> bool`: `compila` con syntax error → (False, "SyntaxError"); `comando` timeout → (False, "timeout").
  5. `benchmark() -> float`: 100 verificaciones mixtas mide ms.
- Pruebas: hash y falsos correctos; bench <1 s.
- Criterio de terminado: Backstage "🔍 Verificar" botón "🧪 Test verificaciones" → "5/5 OK"; input ruta + hash esperado → valida.
- Riesgos y cómo evitarlos: RAM — hash streaming (chunk 64 KB) para archivos grandes; batería — test <1 s; sin internet — local.

