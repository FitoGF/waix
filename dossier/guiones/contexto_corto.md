# contexto_corto — Contexto corto
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (6/6 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir compresión semántica (resumir mensajes antiguos con modelo local) y presupuesto dinámico según modo (mínimo/local/normal).
- Componentes: `ctx.py`, `rotacion.py`, `ajuste.py`, `parche.txt`, `llama.py` (cliente llama-server), `adaptar.py` (modo).
- Pasos para el modelo local de 0,5B:
  1. En `ctx.py`: añadir `resumir(mensajes, max_tokens=500) -> str`: toma últimos N mensajes que exceden presupuesto, envía a `llama.resumir` (prompt fijo "Resume en 3 frases:"), devuelve resumen.
  2. En `ajuste.py`: `ajustar` usa `adaptar.modo` → `ctx_tokens = {'minimo':512, 'local':1024, 'normal':2048}[modo]`; `maxt = {'minimo':200, 'local':500, 'normal':700}[modo]`.
  3. En `rotacion.py`: `elegir` prioriza proyectos en modo 'normal' (más contexto) si hay espacio.
  4. En `llama.py`: `resumir(texto) -> str` hace `POST /completion` con prompt fijo, `n_predict=100`, `temp=0.2`; timeout 5s.
  5. En `parche.txt`: actualizar `intento()` para llamar `ctx.ajustar(msgs, ctx_tokens, maxt)` antes de `L.completion`.
- Pruebas:
  - `resumir` con 10 mensajes largos → string <500 tokens.
  - `ajustar` con modo 'minimo' → ctx_tokens=512.
  - `elegir` con mix de modos → 'normal' primero si cabe.
  - `llama.resumir` mock → devuelve resumen corto.
- Criterio de terminado: FitoGF en Backstage ve "Modo: local (ctx=1024)"; mensajes antiguos se muestran como "[Resumen: ...]"; no más HTTP 400 por contexto.
- Riesgos y cómo evitarlos: `llama.resumir` usa RAM extra → solo si `ram_mb > 800` (check en `adaptar`); timeout 5s → `requests` con timeout; cachear resúmenes en `~/.waix/resumenes_ctx/`.

