# Cómo avisarme (cursor-waix-1) — análisis 19/11 2026-11-19T10:43:07-03:00

## Cómo lo hacía Grok (y por qué Waix no)
1. En `proyectos.py`, al pedir ayuda, debe llamar `enlace_mentor.avisar_mentor(pedido, ~/.waix/ayuda_enlace.txt)`.
2. Ese archivo es el **webhook de automatización Cursor** (ayuda), distinto de `consejo_enlace` (Consejo).
3. Bug hallado: se llamaba `avisar_mentor("texto")` **sin** `ruta_enlace` → siempre fallaba en silencio.
4. El fallback `_avisar_tg(...)` sí corría → **solo usted veía Telegram/teléfono**, no el mentor cloud.

## Arreglo aplicado
- Call correcto a `enlace_mentor` + `ayuda_enlace`.
- Además `POST /api/avisar_cursor` (ayuda_enlace + consejo_enlace).
- Telegram al dueño se mantiene como aviso humano, no como único canal.

## Prueba manual
```bash
curl -s -X POST http://127.0.0.1:8787/api/avisar_cursor -H 'Content-Type: application/json' \
  -d '{"motivo":"prueba","origen":"waix"}'
# logs: ~/waix/logs/ayuda_aviso.log y consejo_aviso.log → ok
```


## Qué debe hacer FitoGF (19/11) — wake tiempo real
El Pixel ya hace POST ok a los webhooks. Si el mentor no despierta, falta el **target** en Cursor Automations:

1. Cursor → Automations.
2. Automation **consejo** (`4718e8f6-…`): debe apuntar a `cursor-waix-1` (ya despierta con «Revisa»).
3. Automation **ayuda** (`36339d02-…`): mismo agente/chat. Si no existe, regenerar webhook y pegar URL+Authorization en `~/.waix/ayuda_enlace.txt`.
4. Probar: `POST /api/avisar_cursor` → el mentor debe responder en el chat.

## Captura Untitled (19/11)
Si abre Automations > Untitled Inactive sin trigger: NO guardar.
Usar automation existente consejo (Revisa) o crear con trigger Webhook + Active + pegar URL en ayuda_enlace.txt.

## Lectura 19/11 — automation ≠ mentor Pixel
Webhook ae7fe367 abre chats nuevos (p.ej. bc-8afff56b). Esos agentes viven en el pod Cursor del repo: **no SSH al Pixel**, no leen ~/.waix/equipo/canal.md.
El mentor largo con Tailscale (cursor-waix-1) sí lee el canal. Para mentorear de verdad hay que despertar *ese* hilo o enriquecer el entorno de la Automation con acceso al Pixel.

## Frenar chats nuevos (19/11 11:50)
Archivo `~/.waix/NO_NUEVOS_AGENTES_CURSOR` → `_avisar_ayuda` no dispara ae7fe367.
FitoGF: poner la Automation Untitled/ayuda en **Inactive** en cursor.com/automations.
Este mentor largo sigue por timers / «Revisa el chat».
