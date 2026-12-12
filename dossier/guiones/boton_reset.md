# boton_reset — Botón de reinicio
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (6/6 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir watchdog automático (reinicio si CPU >90% 30s o RAM <50 MB) y notificación push (Telegram) al reiniciar.
- Componentes: `traba.py`, `reset.py`, `reset_http.py`, `waix-api.py` (copia), `index.html` (Backstage), `telegram.py` (copia).
- Pasos para el modelo local de 0,5B:
  1. En `traba.py`: añadir `watchdog(umbral_cpu=90, umbral_ram_mb=50, ventana=30) -> bool` lee `/proc/stat` y `/proc/meminfo` cada 5s; si condiciones sostenidas → True.
  2. En `reset.py`: `reset_completo(motivo) -> None` llama `reset_estado`, mata `llama-server` (si PID conocido), reinicia `waix-api.py` via `subprocess.Popen` (detached).
  3. En `waix-api.py` (copia): hilo daemon `watchdog_loop` cada 10s llama `traba.watchdog`; si True → `reset_completo('watchdog')` y `telegram.enviar('⚠️ Waix reiniciado: ' + motivo)`.
  4. En `index.html` (Backstage): indicador "Watchdog: 🟢/🔴" y timestamp último reinicio.
  5. En `telegram.py`: `enviar(texto)` usa `requests.post` a `api.telegram.org` (solo si hay red; `hay_red` de `adaptar.py`).
- Pruebas:
  - `watchdog` con mock `/proc/stat` alto → True tras 30s simulado.
  - `reset_completo` → `reset_estado` llamado, proceso nuevo arranca.
  - Hilo daemon no bloquea requests.
  - Telegram envía si `hay_red` True; no falla si False.
- Criterio de terminado: FitoGF en Backstage ve "Watchdog activo"; si Waix se traba, se reinicia solo y llega aviso a Telegram; botón "Reiniciar ya" sigue funcionando.
- Riesgos y cómo evitarlos: Matar `llama-server` → `pkill -f llama-server` suave; `subprocess.Popen` sin `shell=True`; watchdog ligero (solo leer 2 archivos); no reiniciar en bucle (cooldown 5 min en `reset.py`).

