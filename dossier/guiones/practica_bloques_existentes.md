# practica_bloques_existentes — Práctica: usar solo bloques que existen
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir validador de `plano_lineas.json` contra `diccionario.json` (bloques reales) y test de falsos positivos.
- Componentes: `plano_lineas.json`, `diccionario.json`, `bloques_primero` (proyecto), `validar.py`.
- Pasos para el modelo local de 0,5B:
  1. Crear `validar_plano.py`: carga `plano_lineas.json` y `diccionario.json` (clave `bloques`), verifica que cada `bloque` existe en `diccionario['bloques']`.
  2. Añadir `test_plano.py`: plano con 1 bloque real, 1 inventado → `validar_plano` falla con mensaje claro.
  3. En `bloques_primero` (paso 5), integrar `validar_plano` antes de ejecutar.
  4. Crear `generar_plano.py`: extrae bloques usados en `proyectos.py` y genera `plano_lineas.json` válido.
  5. Documentar en `BLOQUES_EXISTENTES.md` ciclo de vida.
- Pruebas:
  - `validar_plano.py` con plano válido → `True`.
  - `validar_plano.py` con `dividir_palabras` (inventado) → `False`, "Bloque no existe: dividir_palabras".
  - `generar_plano.py` → plano 100% válido.
- Criterio de terminado: `waix validar-plano` pasa; FitoGF ve en app (Proyectos → Bloques) "Validar plano" y "Generar desde uso real".
- Riesgos y cómo evitarlos: `diccionario.json` sin clave `bloques` → crear vacía; plano grande → streaming validation.

