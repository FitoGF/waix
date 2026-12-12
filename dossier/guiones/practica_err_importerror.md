# practica_err_importerror — Práctica del error ImportError
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Detector de auto-import circular en `mod_solo.py` y cualquier `.py` del proyecto; integrar en pre-commit.
- Componentes: `mod_solo.py`, `detect_circular.py`, `.pre-commit-config.yaml`.
- Pasos para el modelo local de 0,5B:
  1. Función `tiene_autoimport(ruta: Path) -> bool`: parsea `ast`, busca `ImportFrom(module=nombre_archivo_sin_ext, ...)` o `Import(names=[alias(name=nombre_archivo_sin_ext)])`.
  2. Script `detect_circular.py` que recorre `*.py` del proyecto y reporta offenders.
  3. Añadir hook `detect-circular` en pre-commit.
  4. Test: `mod_solo.py` limpio → ok; `malo.py` con `from malo import x` → detectado.
  5. Test de regresión: 136 proyectos → 0 falsos positivos.
- Pruebas: `tiene_autoimport(Path("mod_solo.py"))` → `False`; `tiene_autoimport(Path("malo.py"))` → `True`.
- Criterio de terminado: Hook bloquea commit si hay auto-import; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → `ast` ligero; batería → solo en commit; sin internet → local.

