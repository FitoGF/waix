# motor_rapido — Motor rápido
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: sin uso (5/5 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Optimizar `llama-server` en móvil (hilos, batch, cache, modelo Q8_0 con fallback Q4_K_M), medir rendimiento y exponer benchmark en la app.  
**Componentes:**  
- Config (hecho): `local_llm.py` (`-t 2 -tb 4 --cache-reuse 256`), `watchdog.sh` persistente, `prompt_fijo.py` (`SISTEMA` + `armar`), modelos en `~/waix/models/`.  
- Lógica de decisión (hecha): `elegir_modelo(hay_q8, ram_mb)`, `aprobar(gen_antes, gen_despues, ram_mb) → gen_despues ≥ 0,95*antes ∧ ram_mb ≥ 200`.  
- Benchmark app (falta): `bench.py` (5 prompts fijos, mide `eval/s` y RAM), `POST /motor/bench`, botón “⚡ Medir motor” con gráfico texto y “Revertir a Q4_K_M” si `ok=False`.  
**Pasos para modelo 0,5B (benchmark):**  
1. `bench.py::correr_bench()`: para cada prompt en `PROMPTS_BENCH` → `time llama-server -p …` captura `eval/s` y RAM; promedia; `ok = aprobar(prom_antes, prom_despues, ram)`.  
2. Endpoint `/motor/bench` lanza `correr_bench` (apaga server antes vía watchdog).  
3. UI: botón “Medir motor” → muestra `tok/s`, `RAM`, `OK/FAIL`; si `FAIL` ofrece botón “Revertir”.  
**Pruebas:**  
- `aprobar(10, 9.6, 500)==True`, `aprobar(10, 9.0, 500)==False`.  
- `correr_bench()` devuelve dict con claves `promedio_tok_s`, `ram_mb`, `ok`.  
- `watchdog.sh` arranca siempre con `-t 2 -tb 4 --cache-reuse 256`.  
**Criterio de terminado:** Bench corre <60 s en app; resultado visible; si `ok=False` sugiere revertir; prueba 120 preguntas no empeora.  
**Uso de FitoGF:** Botón “Reiniciar cerebro” (watchdog) y “⚡ Medir motor” (benchmark).

### Coincidencias
- Config idéntica: `-t 2 -tb 4 --cache-reuse 256`, Q8_0 preferido, fallback Q4_K_M, prompt fijo.  
- Lógica `aprobar` (≥95% speed, ≥200 MB RAM).  
- Estado: 5/5 pasos de config codificados, **sin efecto visible** (falta mover modelo, reiniciar, medir en app).

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | Detalla 5 funciones de config (`args_llama`, `armar`, `elegir_modelo`, `aprobar`, `registrar_medicion`) y tests de cada una. | **Especificación de referencia** para el código ya escrito. |
| **nemotron-3.5-super-vl** | Truncado; confirma pasos 5/5 codificados. | — |
| **nemotron-ultra** | **Añade benchmark automático en app (`bench.py`, endpoint, botón, gráfico, revertir).** | **Ganador para siguiente fase**: convierte config invisible en herramienta medible y reversible para FitoGF. Usar spec de muse para validar lo codificado. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Aplicar `-t 2`, `-tb 4`, `--cache-reuse 256` y un prompt fijo inicial, con modelo Q8_0 y respaldo Q4_K_M, midiendo antes y después. Estado: terminado sin uso, 5/5.
- Componentes: `local_llm.py`, `watchdog.sh`, `prompt_fijo.py`, `medir.py`; modelos `qwen0.5-q8_0.gguf` y respaldo Q4_K_M en `~/waix/models`; prueba fija de 120 preguntas.
- Pasos para el modelo local de 0,5B:
  1. `args_llama(modelo) -> list[str]`: devuelve los argumentos con `-t 2`, `-tb 4` y `--cache-reuse 256`; la misma cadena debe quedar en todos los arranques de `watchdog.sh`.
  2. `armar(usuario, extra="") -> str`: devuelve la constante `SISTEMA` idéntica al principio, luego `extra` y por último `usuario`.
  3. `elegir_modelo(hay_q8, ram_libre_mb) -> str`: elige Q8_0 solo si existe y hay al menos 800 MB libres; si no, el respaldo Q4_K_M.
  4. `aprobar(gen_antes, gen_despues, ram_libre_mb) -> bool`: `True` solo si `gen_despues >= gen_antes*0.95` y la RAM libre es al menos 200 MB.
  5. `registrar_medicion(ruta, antes, despues) -> dict`: guarda en JSON modelo, tokens/s, RAM y si corresponde revertir.
- Pruebas: los argumentos contienen `-t 2`, `-tb 4` y `--cache-reuse 256` y no `-t 4`; `grep` en `watchdog.sh` encuentra la configuración en todos los arranques; `armar` siempre empieza igual; `aprobar(100, 96, 500) -> True` y `aprobar(100, 80, 500) -> False`.
- Criterio de terminado: 5/5 aprobados y la prueba de 120 preguntas sin empeora; si empeora, se revierte a Q4_K_M. FitoGF lo usa desde la app con el botón Reiniciar cerebro. Falta: mover el modelo Q8_0, actualizar `watchdog.sh` en ejecución y reiniciar `llama-server`; hoy no tiene efecto visible.
- Riesgos y cómo evitarlos: RAM crítica con swap saturado; Q8_0 puede agotar la memoria, por eso existe el respaldo. No ejecutar Chromium con el modelo cargado. Menos hilos reducen calor y consumo. Sin internet.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Optimizar llama-server en el teléfono (-t 2, -tb 4, caché reutilizable, modelo Q8_0 con respaldo Q4_K_M) y medir sin empeorar.
- Componentes: `local_llm.py`, `watchdog.sh`, `prompt_fijo.py`, `medir.py`, modelos GGUF (`qwen0.5-q8_0.gguf`, respaldo Q4_K_M).
- Pasos para el modelo local de 0,5B (ya codificados, pasos 5/5):
  1. `local_llm.py` — cambiar `'-t', '4'` por `'-t', '2'` y agregar `'-tb', '4'` al arranque.
  2. `watchdog.sh` — todos los arranques con `'-t 2 -tb 4'` y `'--cache-reuse 256'`; pasa `check` de sintaxis shell.
  3. `prompt_fijo.py` — constante `SISTEMA` (str fija) y `def armar(usuario, extra

## Propuesta de nemotron-ultra
- **Objetivo:** Optimizar `llama-server` en el teléfono (hilos, caché, modelo Q8_0) y medir ganancia real.
- **Componentes (hechos):**  
  - `local_llm.py` modificado (`-t 2 -tb 4 --cache-reuse 256`).  
  - `watchdog.sh` actualizado.  
  - `prompt_fijo.py` con `SISTEMA` y `armar()`.  
  - Modelo `qwen0.5-q8_0.gguf` en `~/waix/models/`.  
  - `medir.py` con `aprobar(gen_antes, gen_despues, ram_libre_mb)`.  
  - Falta: **benchmark automático en app** (botón “Medir motor” que corre 5 prompts fijos, muestra tokens/s y RAM, y guarda resultado en JSON para mentor).
- **Pasos para el modelo local de 0,5B (benchmark):**
  1. `bench.py`: `correr_bench()->dict`:  
     - Prompts fijos en `PROMPTS_BENCH = ["Hola","Explica...",...]`.  
     - Para cada uno: `time llama-server -p prompt ...` captura `eval/s` y `ram`.  
     - Devuelve `{'promedio_tok_s': x, 'ram_mb': y, 'ok': aprobar(...)}`.
  2. Endpoint `POST /motor/bench` en `app_server.py`.
  3. Botón “⚡ Medir motor” en app → muestra gráfico simple (texto) y botón “Enviar a mentor” (POST a API colmena si hay red).
- **Pruebas:**  
  - `aprobar(10, 9.6, 500)` → `True` (≥95%).  
  - `aprobar(10, 9.0, 500)` → `False`.  
  - `correr_bench()` devuelve dict con claves esperadas.
- **Criterio de terminado:** Botón en app ejecuta bench en <60 s; resultado visible; si `ok=False` app sugiere “Revertir a Q4_K_M”.
- **Riesgos y cómo evitarlos:**  
  - RAM: bench apaga `llama-server` antes (ya en `watchdog.sh`).  
  - Batería: bench usa 100% CPU 1 min; avisar “Conecta cargador”.  
  - Sin internet: bench corre igual; envío a mentor se cola localmente.

---

