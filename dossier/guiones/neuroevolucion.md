# neuroevolucion — Neuroevolución: aprender por prueba y error sin internet
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: sin uso (6/6 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Motor de neuroevolución pura (Python, sin red) que optimiza pesos de redes pequeñas ante fallos repetidos de Waix, guarda la mejor variante y reintenta.  
**Componentes:**  
- Núcleo GA (hecho): `red.py` (`decidir`), `mutar.py` (seeded), `seleccion.py` (`mejores`), `evolucion.py` (`evolucionar`), `memoria_evo.py` (JSON), `pajaro.py` (`pasar` demo).  
- Integración real (falta): `evo_hook.py` con `intentar_con_evo(funcion_fallida, args, n_pesos)` → define `puntuar(pesos)` simulando el paso con umbrales inyectados → `evolucionar` → `guardar_mejor` → re-ejecuta con mejor pesos.  
- Disparador: En `project_runner.py` (motor de pasos) tras **3 fallos consecutivos** en mismo paso → llama `intentar_con_evo`.  
- API: `GET /evo/estado` lista últimas evoluciones guardadas.  
- UI: Pantalla “Neuroevolución” con botón “Entrenar pajarito” (demo `pasar`) y comando `evoluciona <tarea>`.  
**Pasos para modelo 0,5B (integración):**  
1. `intentar_con_evo`: `puntuar = lambda w: simular_paso(funcion_fallida, args, w)`; `mejor, _ = evolucionar(puntuar, n_pesos, tam=20, gens=30)`; `guardar_mejor('fallo_<hash>', mejor, score)`; `return funcion_fallida(*args, pesos=mejor)`.  
2. `project_runner` cuenta fallos por paso; al 3º invoca hook.  
3. Endpoint `/evo/estado` lee `memoria_evo.json`.  
**Pruebas:**  
- Núcleo: `decidir([0.5,-0.2],[1,0])==True`, `mutar` reproducible con semilla, `mejores` ordena desc, `evolucionar` converge a ~1.0 en tarea simple, persistencia JSON.  
- Integración: Paso que fallaba (ej. `mejora_generador_medios_2` paso 3) se resuelve tras evo; app muestra “🧬 Neuroevolución aplicada”.  
**Criterio de terminado:** Fallo real resuelto automáticamente; pesos guardados; UI muestra estado.  
**Uso de FitoGF:** Pantalla Neuroevolución → “Entrenar pajarito” / `evoluciona tarea`; auto-trigger en fallos repetidos.

### Coincidencias
- 6 módulos núcleo idénticos (firmas, random seeded, JSON, demo Flappy Bird `pasar`).  
- Estado: 6/6 hechos, **sin uso** (falta integración en bucle de Waix y UI).  
- Offline, semilla fija, límites pop/gen para RAM/CPU.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | Lista 7 pasos (incluye `pasar` demo); dice “fase 2 aplicará a fallos reales”. UI: botón + comando. | Define bien el demo y la UI de usuario. |
| **nemotron-ultra** | **Arquitectura de integración concreta**: `evo_hook.py`, disparador “3 fallos” en `project_runner.py`, función de puntuación inyectando pesos como umbrales, endpoint `/evo/estado`. | **Ganador para integración**: política “3 strikes” y patrón de scoring son accionables ya. Combinar con UI de muse. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Aprender por prueba y error generando variantes, quedándose con la mejor y guardándola en memoria, sin internet. Estado: terminado sin uso, 6/6.
- Componentes: `red.py`, `mutar.py`, `seleccion.py`, `evolucion.py`, `memoria_evo.py`, `pajaro.py`; `memoria_evo.json`; biblioteca estándar `random`.
- Pasos para el modelo local de 0,5B:
  1. `decidir(pesos, entradas) -> bool`: suma `pesos[i]*entradas[i]` y devuelve `True` si la suma es mayor que cero.
  2. `mutar(pesos, escala, semilla) -> list`: crea `random.Random(semilla)` y devuelve una lista nueva mutada, sin modificar la original.
  3. `mejores(poblacion, puntajes, k) -> list`: devuelve los `k` individuos con mayor puntaje, de mejor a peor.
  4. `evolucionar(puntuar, n_pesos, tam=20, gens=30, semilla=1) -> (mejor, historial)`: evoluciona la población y devuelve el mejor individuo y su historial.
  5. `guardar_mejor(ruta, tarea, pesos, puntaje) -> None`: guarda la tarea, los pesos y el puntaje en JSON.
  6. `cargar_mejor(ruta, tarea) -> dict | None`: recupera lo guardado para esa tarea.
  7. `pasar(pesos, huecos) -> int`: cuenta los huecos superados usando `decidir` con `[h, 1-h]`.
- Pruebas: `decidir([1,-1],[1,0]) -> True`; la misma semilla produce la misma mutación; `mejores` ordena por puntaje; el historial final no es peor que el inicial en una tarea simple; guardar y cargar conserva los pesos; `pasar([1,-1],[0.9,0.1]) -> 1`.
- Criterio de terminado: 6/6 aprobados. FitoGF lo usa desde la app en la pantalla Neuroevolución con el botón Entrenar pajarito y el comando `evoluciona <tarea>`. Falta: interfaz y la fase 2, que aplicará la técnica a fallos reales de Waix guardando la mejor variante; no se aplica a los pesos del modelo de texto. Hoy no tiene uso.
- Riesgos y cómo evitarlos: limitar población y generaciones, ejecutar Python puro sin `llama-server`, y pausar si la batería está baja o la RAM está llena. Sin internet y con semilla fija para reproducir resultados.

## Propuesta de nemotron-ultra
- **Objetivo:** Motor de neuroevolución pura (Python) para optimizar pesos de redes pequeñas ante fallos; guardar mejor en memoria.
- **Componentes (hechos):**  
  - `red.py`: `decidir(pesos, entradas)`.  
  - `mutar.py`: `mutar(pesos, escala, semilla)`.  
  - `seleccion.py`: `mejores(poblacion, puntajes, k)`.  
  - `evolucion.py`: `evolucionar(puntuar, n_pesos, tam=20, gens=30, semilla=1)`.  
  - `memoria_evo.py`: `guardar_mejor`, `cargar_mejor`.  
  - `pajaro.py`: `pasar(pesos, huecos)`.  
  - Falta: **integración en loop de Waix** (cuando un paso falla 3 veces → lanza `evolucionar` con función de puntuación que simula el paso; guarda pesos en `memoria_evo`; reintenta con mejor).
- **Pasos para el modelo local de 0,5B (integración):**
  1. `evo_hook.py`: `intentar_con_evo(funcion_fallida, args, n_pesos=5)->resultado`:  
     - Define `puntuar(pesos)`: ejecuta `funcion_fallida(*args)` con pesos inyectados (ej. umbrales), devuelve score (0-1).  
     - `mejor, _ = evolucionar(puntuar, n_pesos)`.  
     - `guardar_mejor('fallo_<hash>', mejor, score)`.  
     - Re-ejecuta `funcion_fallida` con `mejor`; devuelve resultado.
  2. En `project_runner.py` (motor de pasos): tras 3 fallos en mismo paso → llama `intentar_con_evo`.
  3. Endpoint `GET /evo/estado` → muestra últimas evoluciones guardadas.
- **Pruebas:**  
  - `decidir([0.5,-0.2],[1,0])` → `True` (suma>0).  
  - `mutar([1,2],0.1,42)` → lista len 2, valores cercanos.  
  - `mejores([[1],[2]], [0.5,0.9], 1)` → `[[2]]`.  
  - `evolucionar(lambda w: w[0], 1, tam=5, gens=3)` → mejor peso ≈1.0.
- **Criterio de terminado:** Paso que fallaba consistentemente (ej. `mejora_generador_medios_2` paso 3) se resuelve tras evo; app muestra “🧬 Neuroevolución aplicada” y guarda pesos.
- **Riesgos y cómo evitarlos:**  
  - RAM: población 20×5 pesos = 1 KB; trivial.  
  - CPU: 30 gens × 20 inds = 600 evals; cada eval <1 ms → <1 s total.  
  - Sin internet: todo local; mentores solo reciben log si hay red.

---

