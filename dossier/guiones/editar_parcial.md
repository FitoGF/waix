# editar_parcial — Aprender a editar solo una parte de un archivo
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir pruebas de regresión y soporte para edición atómica con backup automático en `parche.py`, y validar que `aplicar_espera.py` maneja errores de encoding.
- Componentes: `parche.py`, `aplicar_espera.py`, `telegram_practica.py` (copia de práctica), `py_compile`, módulo `shutil`.
- Pasos para el modelo local de 0,5B:
  1. Añadir `backup_antes(ruta) -> str` en `parche.py`: copia a `ruta + '.bak-waix-<timestamp>'` y devuelve la ruta del backup.
  2. Modificar `reemplazar_bloque` y `insertar_despues` para llamar a `backup_antes` antes de escribir y verificar con `py_compile` solo si es `.py`.
  3. Crear `test_parche.py` con `pytest`: casos de reemplazo único, múltiples ocurrencias (debe fallar), inserción tras ancla inexistente (debe fallar), y verificación de backup.
  4. En `aplicar_espera.py`, envolver la llamada a `parche` en `try/except` y loguear errores en `~/waix/work/parche_errores.jsonl`.
  5. Añadir comando `waix parche-test` en `proyectos.py` que ejecute `test_parche.py` y reporte OK/FALLA.
- Pruebas: 
  - `reemplazar_bloque('test.py', 'def foo():\\n    pass', 'def foo():\\n    return 1')` → archivo modificado y compila.
  - `reemplazar_bloque('test.py', 'inexistente', 'x')` → lanza `ValueError` y backup existe.
  - `insertar_despues('test.py', 'def foo():', '\\n    print(1)')` → inserción correcta.
  - `aplicar_espera.py` con archivo inexistente → log en `parche_errores.jsonl`.
- Criterio de terminado: `waix parche-test` pasa 100% en Termux; FitoGF ve botón "Probar parche" en app (pantalla Herramientas) que lanza el test y muestra resultado.
- Riesgos y cómo evitarlos: RAM al compilar → `py_compile` usa poca memoria; backups acumulados → limpieza semanal en `watchdog.sh` (borrar `.bak-waix-*` > 7 días).

