# hablar_sin_tailscale — Hablar sin Tailscale
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir reintento exponencial en `enlace_mentor.py`, cifrado de pedidos y test de ida-vuelta.
- Componentes: `enlace_mentor.py`, `rclone`, webhook URL, Google Drive `gdrive:Waix/mentor`, `visto.json`.
- Pasos para el modelo local de 0,5B:
  1. En `avisar_mentor`, añadir `reintentos=3, backoff=2` y `try/except` con `time.sleep(backoff ** intento)`.
  2. Añadir `cifrar_pedido(pedido, clave) -> str`: `base64(json.dumps(pedido).encode())` (clave en `~/.waix/clave_mentor`).
  3. En `leer_del_mentor`, descifrar con `base64.b64decode` y validar esquema JSON.
  4. Crear `test_ida_vuelta.py`: envía pedido dummy, espera respuesta en Drive, verifica contenido.
  5. Añadir métrica `latencia_mentor` en `revisar_mentor` (guarda en `~/waix/work/mentor_latencia.jsonl`).
- Pruebas:
  - `avisar_mentor` con webhook caído → reintenta 3 veces, loguea cada intento.
  - `cifrar_pedido` + `descifrar` → idéntico al original.
  - `test_ida_vuelta.py` → `True` si round-trip < 30s.
  - `revisar_mentor` escribe latencia en JSONL.
- Criterio de terminado: `waix mentor-test` ejecuta ida-vuelta y muestra latencia; FitoGF ve en app (Consejo → Mentor) "Última sincronización: hace X min" y botón "Forzar sincronización".
- Riesgos y cómo evitarlos: `rclone` no instalado → check al inicio, avisa por Telegram; Drive quota → limpiar `visto.json` entradas > 30 días.

