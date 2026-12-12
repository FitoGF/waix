# practica_convertir_video_audio — Práctica: convertir formatos de video y de audio
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir preset "telegram" (VP9/Opus, ≤2 MB/min) y progreso en la app; limpiar `ffmpeg` temporal si falla.
- Componentes: `convertir_media.py`, `app/api.py` (endpoint `/media/convertir`), `app/ui/media.html`, `ffmpeg` (binario del sistema).
- Pasos para el modelo local de 0,5B:
  1. Función `build_ffmpeg_cmd(entrada, salida, preset)` que devuelve lista de args; preset "telegram" = `-c:v libvpx-vp9 -b:v 500k -c:a libopus -b:a 64k`.
  2. En `convertir(entrada, salida, preset="default")`, usar `subprocess.run(cmd, capture_output=True, timeout=300)`; si `returncode!=0`, borrar `salida` y lanzar `RuntimeError`.
  3. Endpoint `/media/convertir` multipart: guarda temporal, llama a `convertir`, stream respuesta con `Content-Disposition: attachment`.
  4. UI: `<progress id=prog>`, JS `fetch` con `ReadableStream` para actualizar barra cada 2 %.
  5. Test: video 10 s MP4 → WebM telegram <2 MB, duración ±0.5 s; fallo simulado (codec inexistente) → archivo temporal borrado.
- Pruebas: `convertir("in.mp4","out.webm","telegram")` → `out.webm` existe, `ffprobe` muestra VP9/Opus, tamaño <2 MB/min; error → no queda basura.
- Criterio de terminado: Botón "Enviar a Telegram" en la app convierte y comparte en <45 s (video 30 s); test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → `ffmpeg` corre aparte, Waix solo streamea; batería → timeout 5 min; sin internet → `ffmpeg` local, presets en código.

