# practica_err_modulenotfounderror — Práctica del error ModuleNotFoundError
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/1 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Ejercicio mínimo para fijar el patrón «import al inicio del módulo» y evitar `ModuleNotFoundError`; desbloquear proyecto de voz atascado.  
**Componentes**: `usa_ruta.py` (nuevo), `test_usa_ruta.py`, módulo `os` stdlib, ruta `~/waix/bin` (Termux).  
**Pasos para modelo 0,5B**:
1. `ruta_bin() -> str`: línea 1 `import os`; `return os.path.expanduser('~/waix/bin')`.  
**Pruebas**:
- `import usa_ruta` sin error.  
- `usa_ruta.ruta_bin().endswith('waix/bin') == True`.  
- `usa_ruta.ruta_bin()` empieza con home del usuario (`/data/data/com.termux/files/home/...` o `C:\\Users\\...`).  
**Criterio de terminado**: Test pasa; Waix usa `ruta_bin()` en scripts que necesitan binarios locales (ej. `llama-server`); patrón «import al inicio» queda en plantilla de pasos; FitoGF no ve UI directa pero evita fallos en arranque.  
**Cómo lo usa FitoGF**: Interno; al arrancar Waix, `ruta_bin()` resuelve ruta de binarios sin error; proyecto `mejora_voz_garganta_2` desbloqueado.

### Coincidencias
- Un archivo `usa_ruta.py` con `import os` al tope.  
- Función `ruta_bin()` devuelve `os.path.expanduser('~/waix/bin')`.  
- Test de importación y verificación de sufijo/prefijo.  
- Trivial, stdlib only, offline.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | Comando interno «ruta_bin» en chat responde la ruta; aplicar lección en `mejora_voz_garganta_2`. | ✅ Útil para verificación manual. |
| **nemotron-3.5-super-vl** | `import os` dentro de la función (funciona pero no recomendado); foco en superar tope de intentos. | ❌ Mal patrón (import dentro de función). |
| **nemotron-ultra** | `import os` línea 1; test automatizado; Waix usa `ruta_bin()` en scripts reales (`llama-server`); FitoGF no ve UI. | **✅ RECOMENDADA**: Patrón correcto (import al tope), uso real en arranque, test automatizado. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Práctica corta para corregir `ModuleNotFoundError`: importar `os` antes de usarlo, y desbloquear el proyecto de voz atascado.
- Componentes: `usa_ruta.py` nuevo, módulo estándar `os`, ruta `~/waix/bin` de Termux.
- Pasos para el modelo local de 0,5B:
  1. `ruta_bin()->str`: con `import os` arriba del archivo, devolver `os.path.expanduser('~/waix/bin')`.
- Pruebas: importar `usa_ruta` sin error; `ruta_bin().endswith('waix/bin')==True`; `ruta_bin()` empieza con la home del usuario.
- Criterio de terminado: 1/1 paso OK y, desde la app, el comando interno «ruta_bin» en el chat responde la ruta; además el patrón «import primero» queda en la plantilla de pasos. Falta solo aplicar la lección en `mejora_voz_garganta_2`; no requiere pantalla propia.
- Riesgos y cómo evitarlos: ninguno relevante de RAM, batería o red; solo biblioteca estándar, offline.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Práctica corta tras error `ModuleNotFoundError` en mejora_voz_garganta_2 paso 3. Corregir importación de archivo inexistente.
- **Componentes:** `usa_ruta.py`, módulo `os` de Python, ruta `~/waix/bin` en el teléfono Pixel con Termux.
- **Pasos para el modelo local de 0,5B:**
  1. `usa_ruta.py` con `def ruta_bin()` que hace `import os` y devuelve `os.path.expanduser('~/waix/bin')`. Importar `os` ANTES de usarlo.
- **Pruebas:** Importar `usa_ruta` en Termux, llamar `ruta_bin()`, assert que retorno sea una string que contenga `'waix/bin'`. Si la carpeta no existe, la función aún devuelve la string (no rompe).
- **Criterio de terminado:** FitoGF ejecuta `usa_ruta.py` desde Termux; si `ruta_bin()` devuelve la path esperada sin error, la práctica está superada y se puede usar en otros proyectos que necesiten rutas locales.
- **Riesgos y cómo evitarlos:** Si `~/waix/bin` no existe, `os.path.expanduser` aún devuelve la string; la función no falla por eso. Asegurar que `import os` esté al inicio del archivo. Sin internet, solo Python estándar.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Paso actual 0/1; falta escribir `usa_ruta.py` con la función `ruta_bin()`, probar import y ejecución en Termux. Conectar a la app Waix como utilidad de rutas locales para otros módulos.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Corregir la práctica de importación: importar `os` antes de usarlo en `ruta_bin`.
- Componentes: `usa_ruta.py`, `os`, `~/waix/bin`.
- Pasos para el modelo local de 0,5B:
  1. Escribe `usa_ruta.py` con `def ruta_bin():` que hace `import os` al inicio y devuelve `os.path.expanduser('~/waix/bin')`.
- Pruebas: `import usa_ruta`; `usa_ruta.ruta_bin() == os.path.expanduser('~/waix/bin')`.
- Criterio de terminado: Waix supera el tope de intentos; FitoGF llama `ruta_bin()` desde Termux y obtiene una ruta válida.
- Riesgos y cómo evitararlos: import dentro de función funciona pero mejor al tope del módulo; sin dependencias pesadas; sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Ejercicio para fijar import `os` antes de usarlo (evitar `ModuleNotFoundError`).
- **Componentes**: `usa_ruta.py`, `test_usa_ruta.py`.
- **Pasos para el modelo local de 0,5B**:
  1. `ruta_bin() -> str`: `import os` (línea 1); `return os.path.expanduser('~/waix/bin')`.
- **Pruebas**:
  - Importa `usa_ruta`; `ruta_bin()` → string terminado en `/waix/bin` (o equivalente Windows).
- **Criterio de terminado**: Test pasa; Waix usa `ruta_bin()` en scripts que necesitan binarios locales (ej. `llama-server`). FitoGF no ve UI directa, pero evita fallos en arranque.
- **Riesgos y mitigación**: Trivial; enseña patrón "import al inicio".

