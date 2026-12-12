# titiritero_gpu_shaders — Titiritero GPU: shaders propios (float32)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: sin uso (4/4 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Detectar capacidad Vulkan + float32 en el dispositivo (sin root), ejecutar fallback CPU y exponer demo medible en la app como base para shaders reales.  
**Componentes:**  
- Núcleo (hecho): `gpu_modo.py` (`elegir_precision`), `shader_plan.py` (`plan_compute`), `kernel_fake.py` (`sumar_vectores` CPU), `titiritero_gpu.py` (`puede_acelerar` = Vulkan ∧ float32).  
- Detección real (falta): `gpu_detect.py` → `tiene_vulkan()` via `termux-vulkan-info` (returncode 0).  
- Demo app (falta): `gpu_demo.py` → `demo()`: fuerza float32, `plan_compute(10000)`, mide `sumar_vectores` CPU (ms), `gpu_ok = puede_acelerar(prec, tiene_vulkan())`.  
- API: `POST /gpu/demo`.  
- UI: Botón “🎮 GPU Demo” muestra “CPU: X ms, GPU: ✓/✗”.  
**Pasos para modelo 0,5B (demo):**  
1. `tiene_vulkan()`: `subprocess.run(['termux-vulkan-info'], capture_output=True).returncode == 0`.  
2. `demo()`: `prec = elegir_precision(False)`; `plan = plan_compute(10000, prec)`; `t0=time(); sumar_vectores(...); t1=time()`; `return {'cpu_ms':(t1-t0)*1000, 'gpu_ok':gpu_ok, 'plan':plan}`.  
3. Endpoint `/gpu/demo` llama `demo()`.  
4. UI renderiza dict.  
**Pruebas:**  
- Núcleo: `elegir_precision(True)=='float16'`, `plan_compute(100,'float32')` dict correcto, `sumar_vectores([1,2],[3,4])==[4,6]`, `puede_acelerar('float32',True)==True`.  
- Demo: `tiene_vulkan()` bool; `demo()` dict con claves esperadas; CPU <200 ms.  
**Criterio de terminado:** Botón ejecuta demo <200 ms; muestra tiempo CPU y flag Vulkan; base lista para compilar shaders con `glslc` (Termux, sin root).  
**Uso de FitoGF:** Pantalla “Titiritero GPU” → “Probar shader” / “GPU Demo”.

### Coincidencias
- 4 funciones núcleo idénticas (precisión, plan, suma CPU, aceleración = Vulkan + float32).  
- `kernel_fake` es CPU; sin root; Vulkan objetivo.  
- Estado: 4/4 hechas, **sin demo ni UI**.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | Define `puede_acelerar` y dice “falta shader real Vulkan/GLSL y conexión interfaz”. | Correcto pero genérico. |
| **nemotron-ultra** | **Demo accionable**: `termux-vulkan-info` para detección real, `gpu_demo.py` bench CPU + flag GPU, endpoint, botón UI, menciona `glslc` para siguiente fase. | **Ganador**: detección estándar Termux, benchmark inmediato en app, camino claro a shaders reales (`glslc`). |

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Sin root, escribir programas propios de GPU en `float32` como un titiritero, eligiendo la precisión según el soporte del teléfono. Estado: terminado sin uso, 4/4.
- Componentes: `gpu_modo.py`, `shader_plan.py`, `kernel_fake.py`, `titiritero_gpu.py`; detección de Vulkan disponible en Termux; alternativa CPU en Python.
- Pasos para el modelo local de 0,5B:
  1. `elegir_precision(soporta_16bit: bool) -> str`: devuelve `"float16"` si hay soporte y `"float32"` si no lo hay.
  2. `plan_compute(n_elementos, precision) -> dict`: devuelve `{n, precision, trabajo="compute"}`; `n <= 0` produce `ValueError`.
  3. `sumar_vectores(a, b) -> list[float]`: suma elemento a elemento; largos distintos producen `ValueError`.
  4. `puede_acelerar(precision, tiene_vulkan) -> bool`: devuelve `True` solo si hay Vulkan y la precisión es `"float32"`.
- Pruebas: `elegir_precision(True) -> "float16"` y `False -> "float32"`; `plan_compute(10,"float32")` devuelve el plan esperado; `sumar_vectores([1,2],[3,4]) -> [4.0,6.0]`; `puede_acelerar("float32", True) -> True` y con `False` devuelve `False`.
- Criterio de terminado: 4/4 aprobados. FitoGF lo usa desde la app en la pantalla Titiritero GPU con el botón Probar shader, que muestra el plan y el resultado de la suma. Falta: un shader real en Vulkan o GLSL y la conexión con la interfaz; hoy `kernel_fake` corre en CPU y el proyecto no tiene uso. Sin root no se puede cambiar el driver del sistema.
- Riesgos y cómo evitarlos: no cargar `llama-server` durante la prueba por la RAM; lotes pequeños para limitar calor y batería; sin internet; si Vulkan no está disponible, usar la alternativa CPU.

## Propuesta de nemotron-ultra
- **Objetivo:** Aprender a escribir shaders compute float32 (sin root) y decidir cuándo acelerar en GPU.
- **Componentes (hechos):**  
  - `gpu_modo.py`: `elegir_precision(soporta_16bit)`.  
  - `shader_plan.py`: `plan_compute(n_elementos, precision)`.  
  - `kernel_fake.py`: `sumar_vectores(a,b)` (CPU fallback).  
  - `titiritero_gpu.py`: `puede_acelerar(precision, tiene_vulkan)`.  
  - Falta: **demo real en app** (botón “GPU Test” que detecta Vulkan via `termux-vulkan-info` o `adb`, corre `sumar_vectores` en CPU y si `puede_acelerar` → muestra “GPU lista” y prepara shader real en siguiente fase).
- **Pasos para el modelo local de 0,5B (demo):**
  1. `gpu_detect.py`: `tiene_vulkan()->bool`: `subprocess.run(['termux-vulkan-info'], capture_output=True).returncode == 0`.
  2. `gpu_demo.py`: `demo()->dict`:  
     - `prec = elegir_precision(False)` (forzado float32).  
     - `plan = plan_compute(10000, prec)`.  
     - `t0=time(); r=sumar_vectores([1.0]*10000,[2.0]*10000); t1=time()`.  
     - `gpu_ok = puede_acelerar(prec, tiene_vulkan())`.  
     - `return {'cpu_ms':(t1-t0)*1000, 'gpu_ok':gpu_ok, 'plan':plan}`.
  3. Endpoint `POST /gpu/demo` en `app_server.py`.
  4. Botón “🎮 GPU Demo” en app → muestra tiempo CPU y si Vulkan disponible.
- **Pruebas:**  
  - `elegir_precision(True)` → `'float16'`; `False` → `'float32'`.  
  - `plan_compute(100, 'float32')` → `{'n':100,'precision':'float32','trabajo':'compute'}`.  
  - `sumar_vectores([1,2],[3,4])` → `[4,6]`.  
  - `puede_acelerar('float32', True)` → `True`.
- **Criterio de terminado:** Botón en app ejecuta demo; muestra “CPU: 12 ms, GPU: ✓” o “✗”; base para futuros shaders reales.
- **Riesgos y cómo evitarlos:**  
  - RAM: arrays 10k floats = 80 KB.  
  - Batería: demo <200 ms.  
  - Sin internet: detección Vulkan offline; shaders futuros se compilarán en Termux con `glslc` (instalable sin root).

