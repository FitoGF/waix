# practica_cambiar_de_forma — Práctica: después de 3 fallos iguales, cambiar de forma
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Integrar `decidir.py` en `proyectos.py` (racha de fallos) y añadir test de umbrales.
- Componentes: `decidir.py`, `proyectos.py`, `pa['racha']`, `pedir_ayuda.py`.
- Pasos para el modelo local de 0,5B:
  1. En `decidir.py`, `que_hago(fallos_iguales)` devuelve `'repetir' | 'cambiar' | 'pedir_ayuda'` (0-2, 3-9, 10+).
  2. En `proyectos.py`, `intento()` tras `pa['racha'] += 1`: `accion = decidir.que_hago(pa['racha'])`; si `'cambiar'` → muta estrategia; si `'pedir_ayuda'` → `pedir_ayuda.pedir(...)`.
  3. Crear `test_decidir.py`: 0→repetir, 2→repetir, 3→cambiar, 9→cambiar, 10→pedir_ayuda, 15→pedir_ayuda.
  4. Añadir `log_racha(pa, accion)` en `~/waix/work/racha_log.jsonl`.
  5. Documentar en `CAMBIAR_FORMA.md` flujo.
- Pruebas:
  - `que_hago(2)` → `'repetir'`.
  - `que_hago(5)` → `'cambiar'`.
  - `que_hago(10)` → `'pedir_ayuda'`.
  - `test_decidir.py` → pass.
  - `proyectos.py` integra y loguea.
- Criterio de terminado: `waix test-racha` pasa; FitoGF ve en app (Consejo → Rachas) gráfico de decisiones por proyecto y botón "Reset racha".
- Riesgos y cómo evitarlos: `pedir_ayuda` en bucle → `decidir` retorna `'pedir_ayuda'` pero `pedir_ayuda.pedir` deduplica por hash; racha no resetea al éxito → añadir `pa['racha'] = 0` en `paso_aprobado`.

