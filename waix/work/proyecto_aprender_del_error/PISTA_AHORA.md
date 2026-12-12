# PISTA_AHORA

## cola_auto_impl paso 8 · escalón 1 — 2026-11-21T01:56:48-03:00

Esc.1 cola_auto_impl paso8 (aprender_del_error): el check hace `any(Path.home()/"waix/work/proyecto_aprender_del_error".glob("*.ultimo_aprobado"))` y hoy no hay NINGÚN `*.ultimo_aprobado` → imprime FALLA. No escriba planes JSON ni scripts que busquen `.extensoo` ni copien a una carpeta inventada `destino/`. En ese directorio de work: copie `aprender.py` → `aprender.py.ultimo_aprobado` (mismo contenido del archivo ya aprobado del proyecto). Luego, si aplica integración: copia_seguridad de `~/waix/bin/aprender.py` y aplique el `.ultimo_aprobado` ahí. El check solo exige que exista al menos un `*.ultimo_aprobado` en ese work.
