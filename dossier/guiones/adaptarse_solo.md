# adaptarse_solo — Adaptarse solo
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (5/5 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Mejorar la detección de recursos y añadir métricas de batería/temperatura para decisiones de modo más precisas.
- Componentes: `adaptar.py` (existente), `/proc/meminfo`, `/sys/class/power_supply/`, `psutil` si está disponible (fallback a archivos).
- Pasos para el modelo local de 0,5B:
  1. Añadir `bateria_pct() -> int`: lee `/sys/class/power_supply/battery/capacity` o `BAT0`; devuelve 0-100 o -1 si falla.
  2. Añadir `temperatura_cpu() -> float`: lee `/sys/class/thermal/thermal_zone0/temp` (milis Celsius); devuelve °C o -1.0.
  3. Modificar `modo(ram_mb, red, bat_pct, temp_c) -> str`: nuevo modo 'ahorro' si `bat_pct < 15` o `temp_c > 60`; mantiene lógica anterior.
  4. Añadir `registrar_metricas(ruta='~/.waix/metricas.jsonl') -> None`: escribe línea JSON con `t, ram_mb, red, bat_pct, temp_c, modo`.
  5. Actualizar `plan()` para incluir `bat_pct` y `temp_c` en el dict devuelto.
- Pruebas:
  - `bateria_pct()` con archivo mock → 85.
  - `temperatura_cpu()` con mock 45000 → 45.0.
  - `modo(400, True, 10, 50)` → 'ahorro'; `modo(1000, False, 50, 40)` → 'local'.
  - `registrar_metricas` crea línea JSON válida.
  - `plan(400, True, 10, 50, 0)` contiene `'modo': 'ahorro'`.
- Criterio de terminado: FitoGF ve en la app (panel Backstage → "Sistema") el modo actual, batería y temperatura actualizados cada 30 s; botón "Forzar modo" permite sobrescribir.
- Riesgos y cómo evitarlos: Lectura de archivos del sistema sin root → usar `try/except` y valores por defecto; no usar `psutil` (pesado); cachear lecturas 10 s para evitar I/O excesivo.

