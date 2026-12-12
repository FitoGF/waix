# jugar_ahorcado — Jugar al ahorcado con las pistas
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (5/5 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir modo "entrenamiento" que genera patrones desde nombres reales de funciones y test de precisión.
- Componentes: `ahorcado.py`, `diccionario.json`, `errores.json`, `proyectos.py`.
- Pasos para el modelo local de 0,5B:
  1. En `ahorcado.py`, añadir `generar_patron(palabra, ocultar=0.6) -> str`: reemplaza `ocultar*100%` de letras por `_` manteniendo primera y última.
  2. Añadir `entrenar(rutas, n=20) -> list`: usa `candidatos(rutas)`, elige `n` palabras, devuelve `[(patron, palabra)]`.
  3. Crear `test_precision.py`: `filtrar(patron, palabras)` debe incluir la palabra original en top-3.
  4. En `usar_pista`, si no hay patrón en el texto, llama a `entrenar` y sugiere uno.
  5. Añadir comando `waix ahorcado-entrenar` que guarda patrones en `~/waix/work/ahorcado_patrones.jsonl`.
- Pruebas:
  - `generar_patron('funcion_larga', 0.5)` → `'f_n_i_n _ a_g_a'` (ejemplo).
  - `entrenar(['diccionario.json'], 5)` → 5 tuplas patrón-palabra.
  - `test_precision.py` → precisión ≥ 80% (palabra original en top-3 de `filtrar`).
- Criterio de terminado: `waix ahorcado-entrenar` genera patrones; FitoGF ve en app (Juegos → Ahorcado) botón "Nueva pista" que muestra patrón generado desde funciones reales.
- Riesgos y cómo evitarlos: `diccionario.json` grande → `candidatos` usa `set` para dedup; patrones muy fáciles → `ocultar` mínimo 0.4.

