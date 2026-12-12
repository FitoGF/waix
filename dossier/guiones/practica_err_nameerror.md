# practica_err_nameerror — Práctica del error NameError
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/1 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Fijar hábito de importar antes de usar para evitar `NameError`; desbloquear `mejora_generador_medios_2` paso 3.  
**Componentes**: `nombres.py` (nuevo), `test_nombres.py`, módulo `math` stdlib, verificador `check` del sistema, botón «Probar suma» en app (pantalla Prácticas).  
**Pasos para modelo 0,5B**:
1. Crear `nombres.py` con línea 1 `import math`.  
2. `def total(lista): return math.fsum(lista)`.  
**Pruebas**:
- `total([1.0, 2.0, 3.0]) == 6.0` (float).  
- `total([]) == 0.0`.  
- `total([0.1, 0.2])` ≈ `0.3` (precisión `fsum`).  
- Check automático: `assert total([1,2,3]) == 6.0 and total([]) == 0.0`.  
**Criterio de terminado**: Test pasa 3/3; FitoGF invoca `total` desde app botón «Probar suma» (llama `python -c "from nombres import total; print(total([1,2,3]))"`) y ve `6.0` en pantalla; `mejora_generador_medios_2` paso 3 desbloqueado.  
**Cómo lo usa FitoGF**: En app, pestaña *Prácticas* → `practica_err_nameerror` → botón «Probar suma» → salida `6.0` confirmando que no hay `NameError`.

### Coincidencias
- Archivo `nombres.py` con `import math` al inicio.  
- Función `total(lista)` usa `math.fsum`.  
- Tests: `[1,2,3]→6.0`, `[]→0.0`, precisión float.  
- Check automático del sistema.  
- Stdlib only, <1 KB RAM, offline.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | Registrar causa del error en módulo JSON `normas`; botón «Probar» en Proyectos > `practica_err_nameerror`; distintivo de aprobada en panel. | ✅ Buena trazabilidad y UI. |
| **nemotron-3.5-super-vl** | `check` importa y verifica; botón «Probar NameError» llama `total([10,20])` → muestra `30.0`; falta conectar botón a WebView local. | ✅ Test concreto, pero integración UI pendiente. |
| **nemotron-ultra** | Test pasa 3/3; botón «Probar suma» en pantalla prácticas ejecuta `python -c ...`; sin `normas` JSON. | **✅ RECOMENDADA** (combinada con muse): Test automatizado + botón real en app + registro en `normas` para historial de aprendizajes. **Recomiendo fusionar**: usar test de nemotron-ultra + botón/UI de muse-ember + registro en `normas` JSON. |

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Corregir el NameError por usar un nombre no definido o no importado. Desbloquear `mejora_generador_medios_2` paso 3.
- Componentes: `nombres.py`; verificador `check` del sistema de proyectos; módulo JSON `normas` para registrar la causa del error.
- Pasos para el modelo local de 0,5B:
  1. `total(lista: list[float]) -> float`: el archivo empieza con `import math` y la función devuelve `math.fsum(lista)`.
- Pruebas: `total([1, 2.5, 3]) -> 6.5`; `total([]) -> 0.0`; el archivo compila sin `NameError`.
- Criterio de terminado: 1/1 pasos aprobados y desbloqueo del proyecto siguiente. FitoGF lo usa desde la app en Proyectos > `practica_err_nameerror` con el botón Probar. Falta: ejecutar el paso, hoy con 0 intentos, y mostrar el distintivo de aprobada en el panel.
- Riesgos y cómo evitarlos: RAM y batería mínimas, solo Python puro. Sin internet. No cargar el modelo para esta práctica.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Corregir NameError por import tardío; escribir `nombres.py` con `total(lista)` usando `math.fsum` y `import math` al inicio.
- Componentes: `nombres.py`, módulo estándar `math`, verificador `check` local.
- Pasos para el modelo local de 0,5B:
  1. `nombres.py` — entrada: `lista` (lista de números); salida: `float` (suma precisa).
     ```python
     import math

     def total(lista):
         return math.fsum(lista)
     ```
- Pruebas: `check` importa `nombres` y verifica: `total([1, 2, 3]) == 6.0`; `total([]) == 0.0`; `total([0.1, 0.2])` es `float` y ≈ `0.3`.
- Criterio de terminado: FitoGF ejecuta desde la app el botón “Probar NameError” que llama `total([10, 20])` y muestra `30.0` en pantalla; sin fallos de nombre. Falta conectar ese botón al servidor local de la WebView.
- Riesgos y cómo evitarlos: RAM mínima (`math` es built-in); sin internet OK. Si `import math` va después de su uso, `check` rechaza y rota el paso.

## Propuesta de nemotron-ultra
- **Objetivo:** Fijar el hábito de importar módulos antes de usarlos para evitar `NameError` en pasos futuros.
- **Componentes:** Archivo `nombres.py` (nuevo), módulo `math` de la stdlib, verificador `check` existente que ejecuta `python -m pytest` o `eval` sobre la función.
- **Pasos para el modelo local de 0,5B:**
  1. Crear `nombres.py` con una línea `import math` al inicio.
  2. Definir `def total(lista): return math.fsum(lista)`.
- **Pruebas:**  
  - Entrada: `total([1.0, 2.0, 3.0])` → Salida esperada: `6.0` (float).  
  - Entrada: `total([])` → Salida esperada: `0.0`.  
  - Check automático: `assert total([1,2,3]) == 6.0 and total([]) == 0.0`.
- **Criterio de terminado:** Test pasa 3/3 veces; FitoGF puede invocar `total` desde la app mediante botón “Probar suma” en la pantalla de prácticas (llama a `python -c "from nombres import total; print(total([1,2,3]))"`).
- **Riesgos y cómo evitarlos:** Ninguno (solo stdlib, <1 KB RAM). Si falla import, el check lo detecta al instante.

---

