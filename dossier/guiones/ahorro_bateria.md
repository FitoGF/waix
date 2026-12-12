# ahorro_bateria — Ahorro de batería
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: archivado (6/6 pasos).

## Propuesta de nemotron-ultra
**Reactiva y fusiona con `integrar_ahorro`** (el trabajo está hecho, falta instalar en producción).  
- Objetivo: Botón “🔋 Ahorro” en la app que detiene entrenamientos, baja consumo y persiste el estado.  
- Componentes: `ahorro.py` (activar/desactivar), `endpoint_ahorro.py` (API), `index.html` (botón), `watchdog.sh`, `telegram.py` (copias de trabajo en `~/waix/work/proyecto_integrar_ahorro/`).  
- Pasos para el modelo local (0,5B):  
  1. `activar(ruta_flag, apagar_modelo, reposo_off) -> dict`: escribe `{"on":true,"t":ts}` en `ruta_flag`; llama `apagar_modelo()` y `reposo_off()`; devuelve `{"ok":true}`.  
  2. `desactivar(ruta_flag, reposo_on) -> dict`: escribe `{"on":false}`; llama `reposo_on()`; devuelve `{"ok":true}`.  
  3. `estado(ruta_flag) -> dict`: lee flag; devuelve `{"on":bool,"t":int|null}`.  
  4. `endpoint_ahorro.manejar(on, ruta_flag, apagar_modelo, reposo_off, reposo_on) -> dict`: si `on` llama `activar`, si no `desactivar`; devuelve resultado.  
  5. Parche `index.html`: en `topDropdownContent` añade `<button onclick="fetch('/api/ahorro',{method:'POST',body:JSON.stringify({on:true})})">🔋 Ahorro</button>`.  
  6. Parche `watchdog.sh`: al inicio, si `~/.waix/ahorro.json` tiene `"on":true` → `exit 0` (no lanza `reposo.py`).  
  7. Parche `telegram.py`: en bucle principal, si ahorro activo → `time.sleep(30)` en vez de 5.  
- Pruebas (check automático):  
  - `activar` → archivo existe, JSON válido, `on:true`, `t` numérico; `apagar_modelo` y `reposo_off` llamados 1 vez.  
  - `desactivar` → `on:false`; `reposo_on` llamado 1 vez.  
  - `estado` sin archivo → `{"on":false,"t":null}`.  
  - `endpoint_ahorro.manejar(true,…)` → delega a `activar`; `false` → delega a `desactivar`.  
  - `watchdog.sh` con flag `on:true` → código de salida 0 sin ejecutar `reposo.py`.  
  - `telegram.py` con flag `on:true` → `sleep` ≥ 25 s.  
- Criterio de terminado: Botón visible en la app (WebView), al pulsarlo cambia icono/texto, detiene entrenamientos y el watchdog no reinicia `reposo.py`; persiste tras reinicio de Termux.  
- Riesgos: RAM (apagar modelo libera ~400 MB), batería (sleep largo en telegram), sin internet (todo local). Mitigación: `apagar_modelo` mata `llama-server`; `reposo_off` cancela `cron`/`at`; tests corren sin red.

---

