# practica_mismo_nombre — Práctica: usar el mismo nombre en todo el archivo
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Linter que detecte variables con distancia Levenshtein ≤2 en mismo ámbito (ej. `agora`/`ahora`); sugerir unificación.
- Componentes: `reloj.py` (ejemplo), `linter_nombres.py`, `app/lint.py`, `python-Levenshtein` (opcional, fallback difflib).
- Pasos para el modelo local de 0,5B:
  1. Función `nombres_sospechosos(codigo) -> list[tuple[nombre1, nombre2, linea]]`: extrae todos `Name(id=...)` stores/loads, agrupa por ámbito (función/módulo), compara pares con `difflib.SequenceMatcher.ratio() > 0.85`.
  2. Auto-fix: renombra el menos frecuente al más frecuente en ese ámbito.
  3. Integrar botón "Revisar nombres" en `app/lint.py`.
  4. Test: `reloj.py` con `agora=5; def doble(): return agora*2` → ok; `agora=5; ahora=6; def f(): return agora+ahora` → detecta par.
  5. Test de regresión: 136 proyectos → <5 falsos positivos.
- Pruebas: `nombres_sospechosos("agora=1; ahora=2; def f(): return agora")` → `[('agora','ahora',2)]`.
- Criterio de terminado: Botón "Revisar nombres" en la app sugiere unificación en <1 s; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → `difflib` stdlib; batería → solo bajo demanda; sin internet → local.

