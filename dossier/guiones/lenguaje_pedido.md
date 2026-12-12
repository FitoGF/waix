# lenguaje_pedido — Distinguir el lenguaje pedido (JS)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Extender `detectar.js` a más lenguajes (Rust, Go, C++) y añadir test multiplataforma.
- Componentes: `detectar.js`, `Node.js`, `lenguajes.py` (para integración).
- Pasos para el modelo local de 0,5B:
  1. En `detectar.js`, añadir detección: `rust` (`fn `, `use `), `go` (`func `, `package `), `cpp` (`#include`, `std::`).
  2. Añadir `detectar_todo(codigo) -> string[]`: devuelve array con todos los lenguajes que matchean (ordenados por confianza).
  3. Crear `test_detectar.js` con 20 snippets (4 por lenguaje) y `assert` de resultado.
  4. En `lenguajes.py`, añadir `detectar_desde_archivo(ruta) -> str`: lee primeras 50 líneas, llama a `node detectar.js`.
  5. Documentar en `DETECTAR.md` heurísticas y limitaciones.
- Pruebas:
  - `node detectar.js 'fn main() {}'` → `'rust'`.
  - `detectar_todo('fn main() { println!(); }')` → `['rust']`.
  - `test_detectar.js` → 100% pass.
  - `detectar_desde_archivo('test.rs')` → `'rust'`.
- Criterio de terminado: `waix detectar-leng test.rs` muestra lenguaje; FitoGF ve en app (Herramientas → Lenguaje) selector automático al crear archivo nuevo.
- Riesgos y cómo evitarlos: Falsos positivos → prioridad por palabras clave únicas (`use ` para Rust); `node` no disponible → fallback a `lenguajes.py` heurístico simple.

