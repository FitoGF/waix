# practica_err_typeerror — Práctica del error TypeError
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/1 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Forzar conversión explícita `int()` antes de operar para corregir `TypeError`; desbloquear `neuroevolucion` paso 5.  
**Componentes:** `tipos.py` (nuevo), verificador estándar.  
**Pasos para modelo 0,5B:**  
1. Escribir `tipos.py`:  
   ```python
   def suma_texto(a, b):
       return int(a) + int(b)
   ```  
**Pruebas:**  
- `suma_texto("2","3") == 5`  
- `suma_texto(2,3) == 5`  
- `suma_texto("10",5) == 15`  
- `suma_texto("a","b")` lanza `ValueError` (esperado por el `check`).  
**Criterio de terminado:** Botón **“Tipos”** (entrada texto) y comando de voz **“suma dos tres”** devuelven `5`; historial de errores registra la corrección.  
**Uso de FitoGF:** Escribe/pronuncia dos números → ve/oye la suma entera; el módulo `normas` anota “TypeError resuelto por conversión explícita”.  

### Coincidencias
- Firma `suma_texto(a,b)` con `int(a)+int(b)`.  
- Acepta `str` numérico e `int`.  
- `ValueError` en entrada no numérica (no silencioso).  

### Diferencias
| Modelo | Aporte clave | Recomendación |
|--------|--------------|---------------|
| muse-ember-1.1 | Registra corrección en historial de errores (`normas`). | ✅ Necesario para “aprender_de_errores”. |
| nemotron-3.5-super-vl | Botón “Tipos” + llamada a servidor local. | ✅ UI concreta. |
| nemotron-ultra | Comando de voz **“suma X Y”** + pista al modelo: “deja que falle, el check lo espera”. | 🏆 **Gana**: Voz nativa en Waix; pista evita que el 0,5B intente `try/except` innecesario. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Corregir `TypeError` por tipos incompatibles mediante conversión explícita a `int`. Desbloquear `neuroevolucion` paso 5.
- Componentes: `tipos.py`; `check` del sistema de proyectos; registro de errores en el módulo `normas`.
- Pasos para el modelo local de 0,5B:
  1. `suma_texto(a, b) -> int`: devuelve `int(a) + int(b)`, aceptando textos numéricos y enteros.
- Pruebas: `suma_texto("2", "3") -> 5`; `suma_texto(2, 3) -> 5`; `suma_texto("10", 5) -> 15`.
- Criterio de terminado: 1/1 aprobado. FitoGF lo ve desde la app en Proyectos > `practica_err_typeerror`. Falta: ejecutar el paso y mostrar en el historial de errores que la causa quedó corregida.
- Riesgos y cómo evitarlos: consumo mínimo, sin internet. Entradas no numéricas deben producir `ValueError` claro, no un error silencioso.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Corregir `TypeError` al indexar lista con str; escribir `tipos.py` con `suma_texto(a, b)` que convierte a int.
- Componentes: `tipos.py`, `check`.
- Pasos para el modelo local de 0,5B:
  1. `tipos.py` — entrada: `a`, `b` (str o int); salida: `int`.
     ```python
     def suma_texto(a, b):
         return int(a) + int(b)
     ```
- Pruebas: `check` verifica `suma_texto('3', '5') == 8`; `suma_texto(2, 3) == 5`; `suma_texto('a', 'b')` lanza `ValueError` (controlado).
- Criterio de terminado: App botón “Tipos” suma dos textos numéricos ingresados por FitoGF y muestra el entero. Falta crear el botón y su llamada al servidor local.
- Riesgos y cómo evitarlos: `ValueError` si no son numéricos; documentar en `check`. RAM mínima, offline.

## Propuesta de nemotron-ultra
- **Objetivo:** Forzar conversión explícita de `str` a `int` antes de operar.
- **Componentes:** Archivo `tipos.py` (nuevo), verificador estándar.
- **Pasos para el modelo local de 0,5B:**
  1. Escribir `tipos.py`:
     ```python
     def suma_texto(a, b):
         return int(a) + int(b)
     ```
- **Pruebas:**  
  - `suma_texto('2', '3')` → `5`.  
  - `suma_texto('0', '-1')` → `-1`.  
  - Check: `assert suma_texto('2', '3') == 5`.
- **Criterio de terminado:** Test pasa; comando de voz “suma dos tres” en app invoca `suma_texto` y devuelve “5”.
- **Riesgos y cómo evitarlos:** Entrada no numérica → `ValueError`; check incluye caso `'a','b'` esperando excepción; modelo debe decidir si valida o deja propagar (pista: “deja que falle, el check lo espera”).

---

