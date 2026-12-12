# archivos_seguros — Archivos inexistentes y /proc sin fallar
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir `escribir_seguro(ruta, texto, backup=True) -> bool` y `listar_seguro(ruta) -> list[str]` para completar CRUD seguro.
- Componentes: `seguro.py` (existente con `leer`, `contar_lineas`, `mem_libre_mb`), `~/.waix/` como base.
- Pasos para el modelo local de 0,5B:
  1. Añadir `escribir_seguro(ruta, texto, backup=True) -> bool`: crea directorios padres; si `backup` y existe, copia a `ruta.bak-<timestamp>`; escribe atómicamente (temp + rename); devuelve True/False.
  2. Añadir `listar_seguro(ruta) -> list[str]`: `os.listdir` con `try/except`; devuelve lista vacía si no existe o error.
  3. Añadir `borrar_seguro(ruta, backup=True) -> bool`: similar a escribir, mueve a `.bak-<timestamp>` en lugar de borrar.
  4. Añadir `tamano_mb(ruta) -> float`: `os.path.getsize` / 1024²; 0.0 si no existe.
  5. Exportar `__all__` con las 7 funciones.
- Pruebas:
  - `escribir_seguro('test.txt','hola')` → archivo creado; segunda vez con backup → `.bak-...` existe.
  - `listar_seguro('~/.waix')` → lista no vacía.
  - `borrar_seguro('test.txt')` → original movido a backup.
  - `tamano_mb('test.txt')` → >0.
- Criterio de terminado: FitoGF usa en app (Gestión de Archivos) botones "Guardar", "Listar", "Borrar seguro" que llaman a estas funciones; feedback visual OK/Error.
- Riesgos y cómo evitarlos: Sin root → solo rutas bajo `~/.waix/`; `os.rename` atómico en mismo FS; no usar `shutil` (pesado); `try/except` en todo.

