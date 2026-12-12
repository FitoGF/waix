# aprender_de_errores — Aprender de mis errores (no repetir, anotar pistas y nube)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (5/5 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir deduplicación de pistas (misma pista + mismo resultado no se repite) y exportar resumen semanal para mentor.
- Componentes: `errores.py` (existente con `contar_repetidos`, `debe_cambiar`, `anotar_pista`, `tasa_sirvio`, `anotar_nube`), `~/.waix/pistas.jsonl`, `~/.waix/nube.jsonl`.
- Pasos para el modelo local de 0,5B:
  1. Añadir `pista_existe(ruta, pista, sirvio) -> bool`: lee líneas JSON; True si hay línea con misma `pista` y `sirvio`.
  2. Modificar `anotar_pista`: antes de escribir, llama `pista_existe`; si True, no duplica.
  3. Añadir `resumen_semanal(ruta_pistas, ruta_nube, dias=7) -> dict`: filtra últimos `dias`; devuelve `{'total_pistas':N, 'sirvieron':M, 'tasa':X, 'nube_veces':K, 'proveedores':{...}}`.
  4. Añadir `exportar_markdown(resumen, salida) -> None`: escribe `resumen_YYYY-MM-DD.md` legible.
  4. Programar en `cron.py` (existente) ejecución cada lunes 08:00; guarda en `~/.waix/resumenes/`.
- Pruebas:
  - `pista_existe` con archivo mock → True/False correcto.
  - `anotar_pista` no duplica entrada idéntica.
  - `resumen_semanal` con datos de 10 días → solo últimos 7.
  - `exportar_markdown` genera archivo con encabezados y tabla.
- Criterio de terminado: FitoGF ve en app (Backstage → "Aprendizaje") botón "Ver resumen semanal" que muestra markdown renderizado; se genera automáticamente cada lunes.
- Riesgos y cómo evitarlos: Archivos JSONL crecen → rotar mensualmente (mantener 3 meses); `cron.py` ya existe, no añadir hilos; todo offline.

