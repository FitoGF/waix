# practica_midi_naturales — Práctica: nota a número MIDI (solo notas naturales)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/1 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Convertir notas naturales (C–B + octava 0–8) a número MIDI `int`; desbloquear `partituras_piano` paso 1 (tras 249 fallos).  
**Componentes:** `midi_simple.py` (nuevo), diccionario `NOTA_BASE = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}`, fórmula `12*(octava+1) + offset`.  
**Pasos para modelo 0,5B:**  
1. Crear `midi_simple.py`:  
   ```python
   NOTA_BASE = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
   def nota_a_midi(nombre):
       n = nombre.strip().upper()
       nota = n[0]
       octava = int(n[1:])          # soporta octavas de 1–2 dígitos
       if nota not in NOTA_BASE:
           raise ValueError("Nota inválida")
       return 12*(octava+1) + NOTA_BASE[nota]
   ```  
**Pruebas:**  
- `nota_a_midi('C4') == 60`  
- `nota_a_midi('A4') == 69`  
- `nota_a_midi('C5') == 72`  
- `nota_a_midi('B3') == 59`  
- `nota_a_midi('E4') == 64`  
- Entrada `'H4'` o `'C#4'` → `ValueError`.  
**Criterio de terminado:** Comando de chat **`nota C4`** devuelve `60`; acceso **“Notas”** en la app funcional e integrado en `partituras_piano`.  
**Uso de FitoGF:** Escribe/pronuncia `nota A4` → Waix responde `69`; botón “Notas” abre teclado musical simple.  

### Coincidencias
- Solo naturales (sin `#`/`b`).  
- Diccionario de offsets + fórmula matemática.  
- Retorno `int`, sin I/O extra.  

### Diferencias
| Modelo | Aporte clave | Recomendación |
|--------|--------------|---------------|
| muse-ember-1.1 | Maneja octavas multi-dígito (`nombre[1:]`). | ✅ Correcto (MIDI 0–8, pero robustez). |
| nemotron-3.5-super-vl | `strip().upper()` + validación de longitud/rango. | ✅ Limpieza defensiva. |
| nemotron-ultra | Asume octava de un dígito (`nombre[1]`). | ❌ Frágil. |
| **Consolidado** | Toma lo mejor de muse + nemotron-3.5: slice `[1:]`, sanitizado, validación explícita. | 🏆 **Recomendado**. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Convertir notas naturales sin `#` ni `b` a número MIDI. Desbloquear `partituras_piano` paso 1 tras 249 intentos fallidos.
- Componentes: `midi_simple.py`; tabla base `{"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}`; fórmula `(octava+1)*12 + base[letra]`.
- Pasos para el modelo local de 0,5B:
  1. `nota_a_midi(nombre: str) -> int`: toma la letra inicial y la octava final, valida ambos y devuelve siempre un entero, nunca texto.
- Pruebas: `"C4" -> 60`; `"A4" -> 69`; `"C5" -> 72`; `"B3" -> 59`; `"E4" -> 64`.
- Criterio de terminado: 1/1 aprobado e integración en `partituras_piano`. FitoGF lo usa desde la app con el comando de chat `nota C4`. Falta: conectar la función a `partituras_piano` y crear el acceso Notas en la app.
- Riesgos y cómo evitarlos: cálculo mínimo, sin internet ni modelo cargado. Los sostenidos y bemoles quedan fuera de esta práctica reducida.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Convertir nota natural (letra C–G + octava) a número MIDI `int`, sin sostenidos ni bemoles.
- Componentes: `midi_simple.py`, diccionario de notas.
- Pasos para el modelo local de 0,5B:
  1. `midi_simple.py` — entrada: `nombre` (str, ej. `'C4'`); salida: `int` (MIDI).
     ```python
     NOTAS = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}

     def nota_a_midi(nombre):
         nombre = nombre.strip().upper()
         letra = nombre[0]
         octava = int(nombre[1:])
         return (octava + 1) * 12 + NOTAS[letra]
     ```
- Pruebas: `check` verifica `nota_a_midi('C4') == 60`; `nota_a_midi('A4') == 69`; `nota_a_midi('C3') == 48`; `type(nota_a_midi('D5')) is int`.
- Criterio de terminado: App botón “MIDI” recibe una nota y muestra el número entero (ej. `C4 → 60`). Falta conectar el botón al servidor local.
- Riesgos y cómo evitarlos: Entrada con `#` o `b` lanza `KeyError`/`ValueError`; validar longitud y rango de octava 0–8 antes de llamar. Bajo consumo.

## Propuesta de nemotron-ultra
- **Objetivo:** Implementar conversión nota natural (C4, A4…) a número MIDI sin alteraciones.
- **Componentes:** Archivo `midi_simple.py` (nuevo), diccionario de offsets de nota base (`C=0, D=2, E=4, F=5, G=7, A=9, B=11`), fórmula `midi = 12*(octava+1) + offset`.
- **Pasos para el modelo local de 0,5B:**
  1. Crear `midi_simple.py` con:
     ```python
     NOTA_BASE = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
     def nota_a_midi(nombre):
         nota = nombre[0].upper()
         octava = int(nombre[1])
         return 12*(octava+1) + NOTA_BASE[nota]
     ```
- **Pruebas:**  
  - `nota_a_midi('C4')` → `60`.  
  - `nota_a_midi('A4')` → `69`.  
  - `nota_a_midi('B3')` → `59`.  
  - Check: `assert nota_a_midi('C4')==60 and nota_a_midi('A4')==69`.
- **Criterio de terminado:** Test pasa; botón “MIDI nota” en app pide nota por voz/teclado y muestra número.
- **Riesgos y cómo evitarlos:** Entrada inválida (ej. ‘H4’) → `KeyError`; check prueba caso malo esperando excepción; modelo añade `try/except` si pista sugiere “valida y lanza ValueError”.

---

