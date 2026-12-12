# usar_diccionario — Consultar el diccionario desde un error
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir cache LRU (max 200 entradas) a `consultar` y test de hit/miss.
- Componentes: `consulta.py` (existente), `cache_lru.py` (nuevo), `test_diccionario.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `class LRUCache: __init__(self, max=200); get(key); put(key,val)` con `collections.OrderedDict`.
  2. `consultar_cache(texto, cache, ruta=None, maximo=3) -> list`: clave = hash(texto+str(maximo)); si hit → cache.get; sino `consultar` original + cache.put.
  3. `resumen_cache(texto, cache, ruta=None, limite=300) -> str`: usa `consultar_cache`.
  4. `test_cache() -> bool`: 10 consultas repetidas → 1 miss, 9 hits; tamaño cache ≤200.
  5. `benchmark() -> float`: 100 consultas únicas vs 100 repetidas → ratio velocidad.
- Pruebas: hit/miss correctos; bench muestra speedup >5x en hits.
- Criterio de terminado: Backstage "📚 Diccionario" botón "🧪 Cache test" → "Hits 9/10, Speedup 7.2x".
- Riesgos y cómo evitarlos: RAM — cache 200 entradas ~50 KB; batería — test <0,3 s; sin internet — local.

