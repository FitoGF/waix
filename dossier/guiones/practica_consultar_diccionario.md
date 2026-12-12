# practica_consultar_diccionario — Práctica: consultar el diccionario etimológico
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir caché LRU y fallback a diccionario local si el módulo etimológico falla; exponer comando `waix:definir <palabra>` en la app.
- Componentes: `consultar.py`, `diccionario_etimologico.json` (ya existe), `router.py` (enrutador local), `app/commands.py` (registro de comandos).
- Pasos para el modelo local de 0,5B:
  1. Añadir `cache = {}` y `MAX_CACHE=100` en `consultar.py`; función `get_cached(palabra)` que devuelve valor o `None`.
  2. Función `set_cached(palabra, valor)` que inserta y expulsa la más antigua si supera `MAX_CACHE`.
  3. Modificar `explicar(pregunta)` para extraer palabra clave, probar caché, luego diccionario, y guardar en caché.
  4. En `app/commands.py`, registrar `definir` que llama a `explicar` y devuelve texto plano.
  5. Añadir test de regresión: 5 consultas repetidas → 1 acceso a disco, 4 a caché.
- Pruebas: `explicar("qué es colmena")` → contiene "colmena" y "apiario"; segunda llamada idéntica → mismo resultado, log muestra "cache hit"; palabra inexistente → "No encontrado en diccionario local".
- Criterio de terminado: Comando `waix:definir colmena` en la app muestra definición en <2 s; test de 120 preguntas mantiene ≥95 % acierto.
- Riesgos y cómo evitarlos: RAM → caché limitado a 100 entradas (~50 KB); batería → sin hilos extra; sin internet → diccionario 100 % local.

