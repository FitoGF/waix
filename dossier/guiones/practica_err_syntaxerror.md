# practica_err_syntaxerror — Práctica del error SyntaxError
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/1 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Consolidar sangrado correcto (4 espacios) en bucles/condicionales para desbloquear `aprender_de_errores` paso 2.  
**Componentes:** `sangria.py` (nuevo), verificador que usa `ast.parse` (detecta `IndentationError` antes de ejecutar).  
**Pasos para modelo 0,5B:**  
1. Crear `sangria.py` con:  
   ```python
   def pares(l: list[int]) -> list[int]:
       res = []
       for x in l:
           if x % 2 == 0:
               res.append(x)
       return res
   ```  
**Pruebas:**  
- `pares([1,2,3,4,5]) == [2,4]`  
- `pares([]) == []`  
- `pares([-2,-1,0]) == [-2,0]`  
- `ast.parse(open('sangria.py').read())` no lanza excepción.  
**Criterio de terminado:** Botón **“Probar pares”** en la app ejecuta la función y muestra la lista; queda enlazado al desbloqueo del siguiente proyecto.  
**Uso de FitoGF:** Proyectos > `practica_err_syntaxerror` > “Probar pares” → ve `[2, 4]` (ejemplo).  

### Coincidencias
- Función `pares` filtrando pares con `for`/`if`/`append`.  
- Sangrado de 4 espacios obligatorio.  
- Compilación/parseo previo a ejecución.  

### Diferencias
| Modelo | Aporte clave | Recomendación |
|--------|--------------|---------------|
| muse-ember-1.1 | Incluye type hints (`list[int]`). | ✅ Buena práctica para 0,5B. |
| nemotron-3.5-super-vl | Usa `compile(..., 'exec')`. | ⚠️ Menos preciso que `ast.parse` para sangrado. |
| nemotron-ultra | Usa `ast.parse` + botón “Probar pares”. | 🏆 **Gana**: `ast.parse` atrapa `IndentationError` seguro; botón de prueba cierra el ciclo UI. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Corregir errores de sintaxis y sangría en Python. Desbloquear `aprender_de_errores` paso 2.
- Componentes: `sangria.py`; `check` con compilación automática; módulo JSON `normas`.
- Pasos para el modelo local de 0,5B:
  1. `pares(l: list[int]) -> list[int]`: recorre con `for`, filtra con `if x % 2 == 0`, sangría de 4 espacios y devuelve la lista nueva.
- Pruebas: `pares([1, 2, 3, 4]) -> [2, 4]`; `pares([]) -> []`; `pares([-2, -1, 0]) -> [-2, 0]`.
- Criterio de terminado: 1/1 aprobado y compilación sin `SyntaxError`. FitoGF lo usa desde la app en Proyectos > `practica_err_syntaxerror`, botón Probar. Falta: ejecutar el paso y enlazar el resultado con el desbloqueo del proyecto siguiente.
- Riesgos y cómo evitarlos: sin carga de RAM ni batería. Sin internet. La práctica no requiere el modelo local en ejecución.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Corregir `SyntaxError` por mala sangría; escribir `sangria.py` con `pares(l)` bien indentado (4 espacios).
- Componentes: `sangria.py`, `check` que compila antes de ejecutar.
- Pasos para el modelo local de 0,5B:
  1. `sangria.py` — entrada: `l` (lista de int); salida: `list[int]` (números pares).
     ```python
     def pares(l):
         resultado = []
         for x in l:
             if x % 2 == 0:
                 resultado.append(x)
         return resultado
     ```
- Pruebas: `check` hace `compile(archivo, 'sangria.py', 'exec')`; luego `pares([1, 2, 3, 4]) == [2, 4]`; `pares([]) == []`; `pares([1, 3]) == []`.
- Criterio de terminado: App botón “Sangría” muestra pares de `[7, 8, 9, 10]` → `[8, 10]`. Falta agregar ese botón en la pantalla del chat.
- Riesgos y cómo evitarlos: `IndentationError` si el modelo usa tabs o 2 espacios; `check` compila y detiene antes de correr. Sin dependencias pesadas.

## Propuesta de nemotron-ultra
- **Objetivo:** Consolidar sangrado correcto (4 espacios) en bucles/condicionales.
- **Componentes:** Archivo `sangria.py` (nuevo), verificador que compila con `ast.parse` y ejecuta.
- **Pasos para el modelo local de 0,5B:**
  1. Crear `sangria.py` con:
     ```python
     def pares(l):
         res = []
         for x in l:
             if x % 2 == 0:
                 res.append(x)
         return res
     ```
- **Pruebas:**  
  - `pares([1,2,3,4,5])` → `[2,4]`.  
  - `pares([])` → `[]`.  
  - `pares([2,4,6])` → `[2,4,6]`.  
  - Check: `assert pares([1,2,3,4,5]) == [2,4]`.
- **Criterio de terminado:** Test pasa; botón “Probar pares” en app ejecuta y muestra lista.
- **Riesgos y cómo evitarlos:** Sangrado mixto tabs/espacios → `ast.parse` lanza `IndentationError`; check lo atrapa y pide corrección.

---

