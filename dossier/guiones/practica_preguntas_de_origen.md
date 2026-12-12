# practica_preguntas_de_origen — Práctica: otras formas de preguntar qué es una palabra
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Ampliar la cobertura de patrones de pregunta al diccionario etimológico y añadir prueba de regresión sobre 50 consultas variadas.
- Componentes: `preguntas.py` (existente), `diccionario.json` (módulo general), `test_preguntas.py` (nuevo), `casos_preguntas.jsonl` (nuevo, 50 líneas).
- Pasos para el modelo local de 0,5B:
  1. `extraer_palabra(pregunta: str) -> str`: quita stopwords y devuelve el token candidato (regex `[a-záéíóúñ]{3,}`).
  2. `normalizar_pregunta(texto: str) -> str`: lower, strip, colapsa espacios; usa `re.sub`.
  3. `coincide_patron(norm: str) -> bool`: True si contiene cualquiera de `["qué significa", "definición de", "de dónde viene", "qué quiere decir", "significado de"]`.
  4. `responder(pregunta: str) -> str`: encadena normalizar → extraer → buscar en diccionario → devuelve "X: <def>" o "No está en mi diccionario.".
  5. `test_regression() -> bool`: carga `casos_preguntas.jsonl`, ejecuta `responder` y compara con salida esperada; imprime "OK" o "FAIL: <caso>".
- Pruebas: `test_regression` debe devolver True en 50/50 casos (incluye acentos, mayúsculas, signos de puntuación, palabras inexistentes).
- Criterio de terminado: FitoGF pulsa "🧪 Probar preguntas" en Backstage → ve "50/50 OK" en <2 s; botón "📝 Añadir caso" guarda nueva línea en `casos_preguntas.jsonl`.
- Riesgos y cómo evitarlos: RAM — funciones ≤20 líneas, sin imports pesados; batería — test corre en <1 s; sin internet — todo local.

