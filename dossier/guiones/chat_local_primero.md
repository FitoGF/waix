# chat_local_primero — Chat local primero
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: archivado (3/3 pasos).

## Propuesta de nemotron-ultra
**Reactiva** (pendiente de integrar en `waix-api.py` live).  
- Objetivo: Chat usa modelo local primero; nube solo si local falla o `wants_search` verdadero; registra modelo usado.  
- Componentes: `waix-api.py` (copia en work), `router.py` (ya existe).  
- Pasos:  
  1. En `agent(text)`: intenta `local_chat(text)`; si excepción o `None` → `cloud_chat(text)`.  
  2. `wants_search(text) -> bool`: split en palabras; cada clave del diccionario `SEARCH_KEYS` cuenta si `palabra == clave` (regex `\bclave\b`).  
  3. Respuesta final: `{"texto":resp, "modelo":"local"|"nube"}`.  
- Pruebas:  
  - `wants_search("busca python")` → `True` (clave “busca”); `wants_search("buscaré")` → `False`.  
  - `agent("hola")` con local OK → `modelo:"local"`.  
  - `agent("hola")` con local caído → `modelo:"nube"`.  
- Criterio: En app, burbuja muestra “🏠 local” o “☁️ nube”; `wants_search` sin falsos positivos.  
- Riesgos: RAM (local primero evita cargar nube), batería (menos red), offline (local siempre).

---

