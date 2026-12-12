# practica_mas_detalles — Práctica: más detalles con origen y «En mi mundo»
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir campo `origen: "diccionario_etimologico" | "mi_mundo"` y sección "En mi mundo" opcional; migrar `detalles.py` a nuevo esquema.
- Componentes: `detalles.py`, `diccionario_etimologico.json` (extendido), `app/api.py` (`/diccionario/detalles`).
- Pasos para el modelo local de 0,5B:
  1. Esquema v2: `{significado, etimologia, en_mi_mundo?, origen}`.
  2. Función `responder_v2(pregunta)` que busca en diccionario, si no hay `en_mi_mundo` usa plantilla genérica "En mi mundo: [contexto Waix]".
  3. Migrar `diccionario_etimologico.json` añadiendo `origen` y `en_mi_mundo` a 20 entradas clave.
  4. Endpoint `/diccionario/detalles` devuelve JSON v2.
  5. Test: 10 consultas → todas tienen 3-4 campos, `origen` presente.
- Pruebas: `responder_v2("qué es colmena")` → `{significado: "...", etimologia: "...", en_mi_mundo: "...", origen: "diccionario_etimologico"}`.
- Criterio de terminado: Comando `waix:detalles colmena` en la app muestra 3 secciones; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → JSON ~50 KB; batería → búsqueda O(1) dict; sin internet → local.

