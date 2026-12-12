# usar_implementar — Usar implementar yo mismo
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: archivado (3/3 pasos).

## Propuesta de nemotron-ultra
**Reactiva** (autonomía: Waix se auto-instala al aprobar).  
- Objetivo: Al cerrar proyecto como “propuesto”, si existe `~/.waix/ok_implementar_<slug>` → ejecuta `bin/implementar.py`.  
- Componentes: `integra.py` (nuevo en `~/waix/bin/`), `implementar.py` (ya existe).  
- Pasos:  
  1. `permiso(slug, ok_dir) -> bool`: `Path(ok_dir)/f"ok_implementar_{slug}".exists()`.  
  2. `al_terminar(proyecto, proyecto_dir, ok_dir, impl) -> None`: si `proyecto["estado"]=="propuesto"` y `proyecto.get("destino")` y `permiso(slug, ok_dir)` → `impl(proyecto_dir, proyecto["destino"])`.  
  3. `registrar(log_path, slug, resultado) -> None`: append JSON line `{"evento":"implementar","slug":slug,"resultado":resultado,"t":time.time()}`.  
- Pruebas:  
  - `permiso("test", "/tmp/ok")` con archivo → `True`; sin archivo → `False`.  
  - `al_terminar` con estado “propuesto” y flag → llama `impl` 1 vez.  
  - `registrar` escribe línea válida JSON.  
- Criterio: En app, proyecto pasa a “implementado” solo si FitoGF creó el flag; log visible en panel “Consejo”.  
- Riesgos: Sin internet (todo local), RAM mínima, batería (ejecución puntual).

