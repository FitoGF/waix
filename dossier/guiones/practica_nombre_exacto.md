# practica_nombre_exacto — Práctica: la función con el nombre exacto que pide la prueba
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (2/2 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Generador de stubs `.pyi` desde tests para forzar nombres exactos; integrar en `check_paso` como verificación previa.
- Componentes: `precio.py`, `cuentas.py` (ejemplos), `gen_stubs.py`, `proyecto.yaml` (campo `stubs`).
- Pasos para el modelo local de 0,5B:
  1. `gen_stubs.py`: parsea test `test_*.py`, extrae `from modulo import nombre` y `assert nombre(...)`, genera `modulo.pyi` con `def nombre(...): ...`.
  2. En `check_paso`, antes de importar, verifica que `stub` existe y `hasattr(modulo, nombre)` para cada nombre.
  3. Test: `precio.py` con `def doble(n):` → stub `def doble(n): ...`; import ok.
  4. Test: `cuentas.py` con `suma, resta` → stub con ambas; import ok.
  5. Test de regresión: 136 proyectos → 0 `ImportError` / `AttributeError` por nombre.
- Pruebas: `gen_stubs` sobre `test_precio.py` → `precio.pyi` con `def doble(n): ...`; `import precio; precio.doble(2)` → `4`.
- Criterio de terminado: `check_paso` valida nombres antes de correr tests; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → stubs <1 KB; batería → generación <200 ms; sin internet → local.

