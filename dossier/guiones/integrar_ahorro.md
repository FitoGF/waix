# integrar_ahorro — Integrar bien el modo ahorro
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (7/7 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Unificar los 7 `aplicar_ahorro*.py` en uno solo con modo dry-run y test de integración completo.
- Componentes: `aplicar_ahorro1..7.py`, `parche.py`, `telegram.py`, `watchdog.sh`, `waix-api.py`, `index.html`, `implementar.py`, `ultimo_aprobado/`.
- Pasos para el modelo local de 0,5B:
  1. Crear `aplicar_ahorro_unificado.py` con `aplicar(todo=True, dry_run=False) -> dict`: itera lista de `(archivo, viejo, nuevo)` y usa `parche.reemplazar_bloque`.
  2. Añadir `verificar_todo() -> bool`: compila `.py`, valida HTML con `html5validator` (si existe), chequea sintaxis bash con `bash -n`.
  3. Crear `test_integracion.py`: copia archivos a `/tmp/waix-test/`, ejecuta `aplicar(dry_run=True)`, verifica diffs esperados.
  4. En `implementar.py`, añadir flag `--ahorro` que llama a `aplicar_ahorro_unificado.aplicar(todo=True)`.
  5. Documentar en `AHORRO.md` los 7 cambios con antes/después.
- Pruebas:
  - `aplicar(dry_run=True)` → devuelve `{'cambios': 7, 'archivos': [...]}` sin modificar originales.
  - `aplicar(todo=True)` + `verificar_todo()` → `True`.
  - `test_integracion.py` → 0 diffs inesperados.
  - `implementar.py --ahorro` → aplica y loguea en `~/waix/work/ahorro_aplicado.log`.
- Criterio de terminado: `waix ahorro-aplicar --dry-run` muestra resumen; FitoGF ve en app (Ajustes → Ahorro) botón "Aplicar modo ahorro" con confirmación y barra de progreso.
- Riesgos y cómo evitarlos: RAM al compilar → `verificar_todo` usa subprocess con `timeout=10`; rollback → `ultimo_aprobado/` es backup inmutable.

