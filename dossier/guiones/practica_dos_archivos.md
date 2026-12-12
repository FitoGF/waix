# practica_dos_archivos — Práctica: si hay que cambiar dos archivos, hacer mi parte y avisar
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (2/2 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Automatizar aviso al mentor cuando se completa una parte de un cambio multi-archivo; integrar en el flujo de pasos del sistema de proyectos.
- Componentes: `parte_a.py`, `parte_b.py` (ejemplos), `proyecto.yaml` (metadatos de pasos), `app/mentor_notify.py`.
- Pasos para el modelo local de 0,5B:
  1. Función `registrar_parte_completada(paso_id, archivo)` en `mentor_notify.py` que escribe `logs/mentor_<paso_id>.json` con `{archivo, timestamp, hash}`.
  2. En `proyecto.yaml`, añadir campo `partes: [parte_a.py, parte_b.py]` al paso relevante.
  3. Modificar `check_paso(paso_id)` para verificar que todos los archivos en `partes` existen y pasan sus tests unitarios.
  4. Si check ok, llamar a `registrar_parte_completada` y disparar notificación local (toast en app + log).
  5. Test: simular paso con 2 archivos; completar solo uno → check falla; completar ambos → check pasa, log generado.
- Pruebas: `check_paso("demo_dos")` con solo `parte_a.py` → False; con ambos → True y `logs/mentor_demo_dos.json` existe.
- Criterio de terminado: En la app, panel "Proyectos" muestra badge "Parte 1/2 ✓" al guardar `parte_a.py`; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → logs <1 KB c/u; batería → sin polling; sin internet → notificación 100 % local.

