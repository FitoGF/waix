# voz_garganta_2 — Garganta 2: voz con anatomía
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir mapeo fonema→parámetros anatómicos extendido (IPA básico) y test de cobertura 40 fonemas.
- Componentes: `articulacion.py`, `sonora.py`, `boca.py` (existentes), `fonemas_ipa.json` (nuevo), `test_anatomy.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `cargar_ipa(ruta: str) -> dict`: JSON `{fonema: {punto, sonora, apertura, redondeado}}`.
  2. `fonema_a_params_ipa(fonema: str, ipa: dict) -> dict`: lookup + defaults.
  3. `test_cobertura() -> bool`: 40 fonemas IPA → todos tienen params completos.
  4. `test_consistencia() -> bool`: `sonora.es_sonora(f) == ipa[f]['sonora']` para 40.
  5. `benchmark() -> float`: 40 lookups <1 ms.
- Pruebas: cobertura 40/40; consistencia 40/40; bench <1 ms.
- Criterio de terminado: Backstage "👄 Garganta 2" botón "🧪 IPA 40" → "40/40 OK"; muestra tabla fonema→parámetros.
- Riesgos y cómo evitarlos: RAM — JSON 40 entradas ~5 KB; batería — test <0,1 s; sin internet — local.

