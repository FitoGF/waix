# practica_err_otro — Práctica del error repetido
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/1 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Forzar al modelo de 0,5B a emitir **solo código Python ejecutable** (sin markdown, sin planes JSON) para desbloquear `gigu_copiloto` y `boton_copiar_codigo`.  
**Componentes:** `solo_codigo.py` (nuevo), validador estricto (`check`) que rechaza bloques ```` ``` ````, llaves `{` o claves `'json'` **antes** de guardar/copiar.  
**Pasos para modelo 0,5B:**  
1. Escribir `solo_codigo.py` conteniendo **exclusivamente**:  
   ```python
   def saludo(n):
       return 'hola ' + n
   ```  
**Pruebas:**  
- `saludo("Ana") == "hola Ana"`  
- `py_compile` / `ast.parse` sin errores.  
- Contenido sin ```` ``` ````, `{`, `'json'`.  
**Criterio de terminado:** En la app (Proyectos > `practica_err_otro`) el botón **“Solo código”** ejecuta `saludo('mundo')` y muestra `hola mundo` en bruto; el botón **Copiar código** solo habilita si el validador aprueba.  
**Uso de FitoGF:** Pulsa “Solo código” → ve salida limpia; pulsa “Copiar código” → porta solo la función lista para pegar.  

### Coincidencias
- Archivo único `solo_codigo.py` con `saludo(n)`.  
- Validación dura contra markdown/JSON.  
- Cero dependencias, offline, RAM mínima.  

### Diferencias
| Modelo | Aporte clave | Recomendación |
|--------|--------------|---------------|
| muse-ember-1.1 | Vincula desbloqueo de `gigu_copiloto` y `boton_copiar_codigo`. | ✅ Contexto de proyecto útil. |
| nemotron-3.5-super-vl | Detalla heurística de rechazo (caracteres prohibidos). | ✅ Implementación concreta del `check`. |
| nemotron-ultra | Propone **reintento automático (máx. 30) con pista “solo código”** y verificación vía `exec`/`eval`. | 🏆 **Gana**: el reintento guiado es crítico para un 0,5B que alucina markdown; `exec`/`eval` confirma ejecutabilidad real. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Aprender a entregar solo código Python ejecutable, sin planes JSON ni markdown. Desbloquear `gigu_copiloto` y `boton_copiar_codigo`.
- Componentes: `solo_codigo.py`; validador del `check` que rechaza JSON y bloques markdown; botón Copiar código de la app.
- Pasos para el modelo local de 0,5B:
  1. `saludo(n: str) -> str`: devuelve `"hola " + n`, sin texto adicional fuera de la función.
- Pruebas: `saludo("Ana") -> "hola Ana"`; `py_compile` sin errores; el contenido no contiene ```` ``` ```` ni claves de plan JSON.
- Criterio de terminado: 1/1 aprobado. FitoGF lo verifica desde la app en Proyectos > `practica_err_otro`. Falta: conectar el validador al botón Copiar código para rechazar salidas no ejecutables antes de guardarlas.
- Riesgos y cómo evitarlos: consumo mínimo y funcionamiento sin internet. Si la salida no es código, el `check` la rechaza sin gastar más intentos.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Evitar que el modelo devuelva planes JSON o markdown; escribir `solo_codigo.py` solo con código Python.
- Componentes: `solo_codigo.py`, verificador que inspega texto antes de importar.
- Pasos para el modelo local de 0,5B:
  1. `solo_codigo.py` — entrada: `n` (str); salida: `str` (`'hola ' + n`).
     ```python
     def saludo(n):
         return 'hola ' + n
     ```
- Pruebas: `check` rechaza si el archivo contiene ```` ``` ````, `{` o `'json'`; luego importa y verifica `saludo('Ana') == 'hola Ana'` y `saludo('') == 'hola '`.
- Criterio de terminado: App muestra botón “Solo código” que ejecuta `saludo('mundo')` y muestra `hola mundo` sin bloques de código ni JSON. Falta vincular el botón al servidor local.
- Riesgos y cómo evitarlos: Salida vacía si el modelo devuelve plan; `check` filtra antes de ejecutar. Batería/RAM insignificantes.

## Propuesta de nemotron-ultra
- **Objetivo:** Entrenar al modelo a emitir **solo código Python** sin markdown ni JSON envolvente.
- **Componentes:** Archivo `solo_codigo.py` (nuevo), verificador que lee el archivo y ejecuta `exec`/`eval` directo.
- **Pasos para el modelo local de 0,5B:**
  1. Escribir `solo_codigo.py` con **exclusivamente**:
     ```python
     def saludo(n):
         return 'hola ' + n
     ```
- **Pruebas:**  
  - Entrada: `saludo('mundo')` → `'hola mundo'`.  
  - Entrada: `saludo('')` → `'hola '`.  
  - Check: `assert saludo('mundo') == 'hola mundo'`.
- **Criterio de terminado:** Archivo contiene **solo** la función (sin ```python, sin comillas, sin plan); test pasa; botón “Probar saludo” en app llama al archivo y muestra resultado en chat.
- **Riesgos y cómo evitarlos:** Modelo añada texto extra → check falla por `SyntaxError` o salida vacía; reintento automático (máx. 30) con pista “solo código”.

---

