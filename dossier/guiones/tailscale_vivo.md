# tailscale_vivo — Conexión siempre viva
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir métrica de uptime % (ventana 24 h) y notificación push local (Termux:API) además de Telegram.
- Componentes: `tailscale_vivo.py` (existente), `metricas_ts.py` (nuevo), `test_ts.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `uptime_24h(estado_path: str) -> float`: lee JSONL eventos `{t, up:bool}` últimos 86400 s → `% up`.
  2. `notificar_local(mensaje: str) -> bool`: `subprocess.run(["termux-notification","-t","Tailscale","-c",mensaje], capture_output=True).returncode==0`.
  3. `chequeo_mejorado(...) -> str`: usa `notificar_local` si `termux-notification` existe, sino Telegram.
  4. `test_uptime() -> bool`: eventos sintéticos 50% up → 50.0.
  5. `test_notificacion() -> bool`: mock `subprocess.run` → verifica args.
- Pruebas: uptime correcto; notificación local/Telegram según disponibilidad.
- Criterio de terminado: Backstage "📡 Tailscale" muestra "Uptime 24h: 98.7%" y botón "🔔 Probar aviso" lanza notificación local.
- Riesgos y cómo evitarlos: RAM — eventos 24h ~200 KB; batería — ping cada 5 min (ya existe); sin internet — ping local, notificación local.

