# multilenguaje — Módulos en varios lenguajes
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (6/6 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir soporte para Python type hints en `coincide.py` y test de portabilidad sh/node/python.
- Componentes: `lenguajes.py`, `coincide.sh`, `coincide.js`, `coincide.py` (nuevo), `registrar`.
- Pasos para el modelo local de 0,5B:
  1. Crear `coincide.py` con `coincide(patron, palabra) -> bool`: misma lógica que `.sh` y `.js`.
  2. En `lenguajes.py`, `ejecutar` detecta `.py` y usa `[sys.executable, '-c', codigo]`.
  3. Añadir `test_portabilidad.py`: para cada `coincide.*`, prueba 20 patrones (incluye `_`, letras, espacios) y verifica que todos dan mismo resultado.
  4. En `registrar`, añadir campo `version` (hash del archivo) para detectar cambios.
  5. Crear `actualizar_coincide.sh`: regenera `.sh` y `.js` desde `.py` (source of truth).
- Pruebas:
  - `python coincide.py 'a _ c' 'abc'` → `True`.
  - `test_portabilidad.py` → 100% consistencia entre 3 implementaciones.
  - `registrar` guarda `version` (sha256[:8]).
  - `actualizar_coincide.sh` → archivos idénticos en lógica.
- Criterio de terminado: `waix multileng-test` pasa; FitoGF ve en app (Herramientas → Multilenguaje) selector de lenguaje para `coincide` y botón "Test portabilidad".
- Riesgos y cómo evitarlos: `sh` vs `bash` → shebang `#!/bin/sh` y probar en `dash`; `node` no instalado → `lenguajes.detectar` devuelve `None`.

