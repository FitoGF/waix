# mejora_neuroevolucion_2 — Mejora: Neuroevolución 2
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (2/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Utilidades reusables para neuroevolución: normalizar puntajes, tamaño mínimo de élite y nombre de experimento con padding numérico.  
**Componentes**: `neuroevol.py` (3 funciones), `test_neuroevol.py`, script de entrenamiento offline (Kaggle/Termux), pantalla *IA* en app (lista experimentos).  
**Pasos para modelo 0,5B** (pasos 1-2 hechos):
1. `normalizar_puntajes(xs: list[float]) -> list[float]`: vacío → `[]`; suma 0 → lista de ceros; si no `x / sum(xs)` (suma ≈ 1.0).  
2. `tam_elite(tam: int) -> int`: `max(2, tam)`.  
3. `nombre_experimento(base: str, n: int) -> str`: `f"{base}_{n:03d}"` (ej. `xor_001`, `test_042`).  
**Pruebas**:
- `normalizar_puntajes([1,2,3])` → `[0.166..., 0.333..., 0.5]` (suma 1.0).  
- `normalizar_puntajes([]) == []`; `normalizar_puntajes([0,0]) == [0.0, 0.0]`.  
- `tam_elite(1) == 2`; `tam_elite(5) == 5`.  
- `nombre_experimento('xor', 1) == 'xor_001'`; `nombre_experimento('test', 42) == 'test_042'`.  
**Criterio de terminado**: Test pasa; script de entrenamiento (Kaggle) usa `nombre_experimento` para checkpoints; app pantalla *IA* lista `xor_001`, `xor_002`…; FitoGF ve experimentos.  
**Cómo lo usa FitoGF**: En app, pestaña *IA* → lista de experimentos con nombres ordenados; lanza entrenamientos offline desde Termux/Kaggle.

### Coincidencias
- Tres funciones puras, sin dependencias.  
- `normalizar_puntajes` maneja vacío y suma 0.  
- `tam_elite` mínimo 2.  
- Offline, trivial RAM.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | `nombre_experimento('xor', 3) == 'xor_3'` (sin padding). | ❌ Orden lexicográfico rompe secuencia (`xor_10` < `xor_2`). |
| **nemotron-3.5-super-vl** | `nombre_experimento('exp', 3) == 'exp_3'` (sin padding). | ❌ Mismo problema. |
| **nemotron-ultra** | `nombre_experimento(base, n) -> f"{base}_{n:03d}"` (padding 3 dígitos). Usado en checkpoints Kaggle y app. | **✅ RECOMENDADA**: Padding asegura orden correcto; integración real en entrenamiento y app. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Hacer reusable el motor de neuroevolución: normalizar puntajes, tamaño mínimo de élite y nombres de experimento.
- Componentes: motor de `neuroevolucion` existente, listas de floats, nombres de carpeta/archivo de experimento; hoy sin UI.
- Pasos para el modelo local de 0,5B:
  1. `normalizar_puntajes(xs:list)->list[float]`: dividir por la suma; vacío → `[]`; suma 0 → lista de ceros.
  2. `tam_elite(tam:int)->int`: `max(2, tam)`.
  3. `nombre_experimento(base:str, n:int)->str`: `f"{base}_{n}"` con espacios reemplazados por `'_'`.
- Pruebas: `normalizar_puntajes([1,1])==[0.5,0.5]` y suma ≈1.0; `normalizar_puntajes([])==[]`; `tam_elite(1)==2`, `tam_elite(5)==5`; `nombre_experimento('xor',3)=='xor_3'`.
- Criterio de terminado: 3/3 pasos OK, prueba de 120 preguntas sin empeorar, y desde la app/Termux, comando «experimento» crea el experimento con nombre y puntajes normalizados visibles. Falta conectar al motor fuera del ejemplo XOR y darle pantalla mínima; hoy es solo lógica.
- Riesgos y cómo evitarlos: la evolución consume CPU/batería: topes de población y generaciones, usar pocos núcleos, pausar si el swap está saturado; offline.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Mejoras a neuroevolución 2: funciones `normalizar_puntajes`, `tam_elite`, `nombre_experimento`, cada una con prueba automática. Fuera del ejemplo XOR.
- **Componentes:** Motor evolutivo de Waix, listas de puntajes, nombre base para experimentos.
- **Pasos para el modelo local de 0,5B:**
  1. `normalizar_puntajes(xs)->list[float]`: suma 1.0; si lista vacía, devuelve `[]`.
  2. `tam_elite(tam)->int`: mínimo 2; si `tam` < 2, devuelve 2.
  3. `nombre_experimento(base, n)->str`: combina `base` y `n` en un string identificador, ej. `"exp_001"`.
- **Pruebas:** `normalizar_puntajes([1,1])` → `[0.5,0.5]` (suma 1). `normalizar_puntajes([])` → `[]`. `tam_elite(1)` → 2. `tam_elite(5)` → 5. `nombre_experimento("test", 3)` → `"test_3"`.
- **Criterio de terminado:** FitoGF ejecuta asserts; si pasan, el módulo evolutivo está listo para reutilizarse en nuevos problemas offline.
- **Riesgos y cómo evitarlos:** `normalizar_puntajes` debe manejar suma cero (devolver igual distribution o `[]`). `tam_elite` validar mínimo 2. Sin dependencias, offline.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Derivado de `neuroevolucion`, pausado en serie tras `mejora_voz_garganta_2`. Falta implementar y probar; luego conectar a la app Waix como motor de evolución local.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Utilidades reusables de neuroevolución: normalizar puntajes, tamaño de elite y nombre de experimento.
- Componentes: `neuro.py`, motor XOR existente, diccionarios JSON.
- Pasos para el modelo local de 0,5B:
  1. `normalizar_puntajes(xs:list[float])->list[float]`: vacío → `[]`; suma 0 → ceros; si no `x/suma(xs)`.
  2. `tam_elite(tam:int)->int`: mínimo `2`.
  3. `nombre_experimento(base:str,n:int)->str`: `f'{base}_{n}'`.
- Pruebas: `normalizar_puntajes([1,2,3])` → `[0.166...,0.333...,0.5]` (suma 1.0); `tam_elite(1)` → `2`; `nombre_experimento('exp',3)` → `'exp_3'`.
- Criterio de terminado: Waix usa estas funciones en entrenamientos locales y guarda métricas en diccionarios JSON para uso offline.
- Riesgos y cómo evitararlos: entrenar en teléfono consume RAM; usar Kaggle para cargas pesadas; sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Utilidades reusables para neuroevolución (normalizar, élite, nombre experimento).
- **Componentes**: `neuroevol.py` (3 funciones), `test_neuroevol.py`.
- **Pasos para el modelo local de 0,5B** (pasos 1-2 hechos):
  3. `nombre_experimento(base: str, n: int) -> str`: `f"{base}_{n:03d}"` (ej. `xor_001`).
- **Pruebas**:
  - `nombre_experimento('xor', 1)` → `'xor_001'`.
  - `nombre_experimento('test', 42)` → `'test_042'`.
- **Criterio de terminado**: Test pasa; usado por script de entrenamiento offline (Kaggle) para nombrar checkpoints. FitoGF ve experimentos en app (pantalla *IA* → lista `xor_001`, `xor_002`…).
- **Riesgos y mitigación**: Función trivial, sin RAM.

---

