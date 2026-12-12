# practica_finanzas_preguntas — Práctica: preguntas de wallets cripto y banca tradicional
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir base de conocimiento local `finanzas_kb.json` (50 Q&A) y búsqueda semántica ligera (TF-IDF + cosine) para responder sin modelo.
- Componentes: `finanzas_qa.py`, `finanzas_kb.json`, `sklearn.feature_extraction.text.TfidfVectorizer` (ya en entorno), `app/api.py` (`/finanzas/preguntar`).
- Pasos para el modelo local de 0,5B:
  1. Cargar `finanzas_kb.json` → listas `preguntas`, `respuestas`.
  2. `vectorizer = TfidfVectorizer().fit(preguntas)` al iniciar; guardar matriz `X`.
  3. Función `responder(pregunta)`: `vec = vectorizer.transform([pregunta])`, `sim = cosine_similarity(vec, X)[0]`, `idx = argmax(sim)`, si `sim[idx]>0.3` devolver `respuestas[idx]` else "No tengo info, consulta a tu banco".
  4. Endpoint `POST /finanzas/preguntar` → `{respuesta}`.
  5. Test: 20 preguntas conocidas → ≥18 correctas; 10 desconocidas → todas "No tengo info".
- Pruebas: `responder("qué es USDT")` → contiene "Tether" y "stablecoin"; `responder("cómo hago un PIX")` → contiene "chave PIX"; `responder("precio del café")` → "No tengo info...".
- Criterio de terminado: Botón "Preguntar finanzas" en la app responde en <300 ms offline; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → TF-IDF matriz ~200 KB; batería → inferencia <5 ms; sin internet → 100 % local.

