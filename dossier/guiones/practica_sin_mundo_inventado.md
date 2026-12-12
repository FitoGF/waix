# practica_sin_mundo_inventado — Práctica: no inventar un sentido de Waix
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Extender `limpio.py` para detectar y filtrar frases "En mi mundo" en respuestas generadas.
- Componentes: `limpio.py` (existente), `filtro_mundo.py` (nuevo), `test_limpio.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `tiene_mundo_inventado(texto: str) -> bool`: regex `r"en mi mundo"` case-insensitive.
  2. `limpiar_respuesta(texto: str) -> str`: si `tiene_mundo_inventado` → devuelve texto antes de esa frase (strip); sino original.
  3. `responder(pregunta: str) -> str`: usa `limpiar_respuesta` sobre la respuesta base del diccionario.
  4. `test_filtro() -> bool`: 10 casos con/sin frase, mayúsculas, medio de frase → salida esperada.
  5. `test_integracion() -> bool`: llama `responder` con 5 preguntas reales → ninguna contiene "en mi mundo".
- Pruebas: 15/15 asserts.
- Criterio de terminado: Botón "🧹 Limpio test" en Backstage muestra "15/15 OK"; chat real ya no emite la frase.
- Riesgos y cómo evitarlos: RAM — regex simple; batería — test <0,3 s; sin internet — local.

