# razonamiento — Razonamiento: interiorización, concordancia, lógica y analítica
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Unificar 4 etapas en `razonar.py` con API `responder(pregunta, etapa) -> str` y test fijo 120 ítems.
- Componentes: `r1_respuestas.md`..`r4_respuestas.md` (existentes), `razonar.py` (nuevo), `test_razonamiento.jsonl` (nuevo, 120 líneas).
- Pasos para el modelo local de 0,5B:
  1. `cargar_etapa(n: int) -> dict`: lee `r{n}_respuestas.md` (formato `P: ...\nR: ...`) → dict `pregunta→respuesta`.
  2. `responder(pregunta: str, etapa: int) -> str`: normaliza pregunta (lower, strip, quita `?`) → busca en dict etapa → devuelve respuesta o "No sé.".
  3. `test_120() -> tuple[int,int]`: carga `test_razonamiento.jsonl` (campos `pregunta,etapa,esperada`) → cuenta aciertos.
  4. `benchmark() -> float`: 120 consultas mide ms total.
  5. `api_endpoint() -> dict`: `{"pregunta":..., "etapa":..., "respuesta":...}` para Backstage.
- Pruebas: 120/120 aciertos; bench <500 ms.
- Criterio de terminado: Backstage pestaña "🧠 Razonar" con select etapa 1-4, input pregunta, botón "Preguntar" → muestra respuesta; botón "🧪 Test 120" muestra "120/120".
- Riesgos y cómo evitarlos: RAM — 4 dicts ~50 KB; batería — test 120 <0,5 s; sin internet — local.

