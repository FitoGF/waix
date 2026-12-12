# voz_garganta — Garganta sintética (voz por código)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir export WAV (PCM 16-bit 16 kHz mono) desde `sintetizar` y test de duración esperada.
- Componentes: `garganta.py`, `sintetizar.py`, `demo_cli.py` (existentes), `export_wav.py` (nuevo), `test_voz.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `params_a_samples(params: dict, dur=0.1, sr=16000) -> array('h')`: genera senoidal simple según `params['fonema']` (mapeo fijo vocales→freq).
  2. `sintetizar_wav(texto: str, ruta: str) -> None`: concatena samples de cada fonema → `wave.write(ruta, sr, bytes)`.
  3. `test_duracion() -> bool`: "hola" (4 fonemas) → duración 0.4 s ±0.05.
  4. `test_wav_valido() -> bool`: `wave.open` lee header → canales=1, sr=16000, bits=16.
  5. `benchmark() -> float`: "hola mundo" → WAV 0.8 s genera en <200 ms.
- Pruebas: duración y header correctos; bench <200 ms.
- Criterio de terminado: Backstage "🗣️ Garganta" input texto + botón "💾 WAV" → descarga `voz.wav`; botón "🧪 Test" → "Duración OK, Header OK, 145 ms".
- Riesgos y cómo evitarlos: RAM — WAV 1 s ~32 KB; batería — síntesis simple sin ML; sin internet — local.

