# errores_limpios — Errores limpios: sin rutas como patrón y cada error en su lenguaje
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Extender `limpiar_errores.py` para deduplicar por hash de contenido y añadir métrica de reducción en `propuesta_aprender_error.py`.
- Componentes: `limpiar_errores.py`, `propuesta_aprender_error.py`, `prueba_lenguaje.py`, `errores.json`, `errores_bash.json`, `entreno_local.py`.
- Pasos para el modelo local de 0,5B:
  1. En `limpiar_errores.py`, cambiar clave de deduplicación a `hashlib.sha256(json.dumps(err, sort_keys=True).encode()).hexdigest()[:16]`.
  2. Añadir `estadisticas(ruta) -> dict` que devuelve `{'total': n, 'unicos': m, 'reduccion': f'{100*(n-m)/n:.1f}%'}`.
  3. En `propuesta_aprender_error.py`, importar `estadisticas` y escribir reporte en `~/waix/work/errores_limpios_reporte.txt`.
  4. Añadir test en `prueba_lenguaje.py`: `probar()` ahora verifica que `errores.json` y `errores_bash.json` tienen 0 duplicados por hash.
  5. Crear `limpiar_todo.sh` que llama a `limpiar_errores.py` y `propuesta_aprender_error.py` en secuencia.
- Pruebas:
  - `limpiar_errores.py` con 10 errores, 3 duplicados exactos → `unicos=7`, `reduccion='30.0%'`.
  - `prueba_lenguaje.py` crea JSONs vacíos → `probar()` devuelve `({'total':0,'unicos':0,'reduccion':'0.0%'}, {'total':0,'unicos':0,'reduccion':'0.0%'})`.
  - `propuesta_aprender_error.py` genera reporte con métricas.
- Criterio de terminado: `bash limpiar_todo.sh` ejecuta sin errores; FitoGF ve en app (pantalla Consejo → "Errores") el % de reducción y botón "Limpiar ahora".
- Riesgos y cómo evitarlos: I/O en disco → usar `orjson` si disponible (fallback a `json`); backup previo obligatorio en `limpiar_errores.py`.

