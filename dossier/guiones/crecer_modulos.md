# crecer_modulos — Crecer por módulos
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (5/5 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir versionado semántico en `modulos.json`, dependencias entre módulos y auto-carga ordenada.
- Componentes: `modulos.py` (existente), `modulos.json` (existente), `cron.py` (para actualización diaria).
- Pasos para el modelo local de 0,5B:
  1. Modificar `registrar`: acepta `version='0.1.0'` y `dependencias=['otro_modulo']`; guarda en `modulos.json` con esquema `{nombre: {archivo, version, deps, activo}}`.
  2. Añadir `resolver_deps(nombre) -> list[str]`: DFS topológico; detecta ciclos → lanza `ValueError`.
  3. Modificar `cargar`: llama `resolver_deps` y carga en orden; si falla compila → desactiva módulo y dependientes.
  4. Añadir `actualizar_todos() -> dict`: para cada módulo activo, `compila(archivo)`; si False → `quitar`; devuelve `{'ok':[], 'fallaron':[]}`.
  5. En `cron.py`: programar `actualizar_todos` diario 04:00; log en `eventos_bg`.
- Pruebas:
  - `registrar('a','a.py','1.0.0',['b'])` → JSON correcto.
  - `resolver_deps('a')` con `b` sin deps → `['b','a']`.
  - Ciclo `a->b->a` → `ValueError`.
  - `cargar('a')` carga `b` primero.
  - `actualizar_todos` con módulo roto → lo desactiva.
- Criterio de terminado: FitoGF en app (Gestión Módulos) ve versión, dependencias, estado; botón "Actualizar ahora" corre `actualizar_todos`; log en Backstage.
- Riesgos y cómo evitarlos: `modulos.json` lock → `fcntl`; import dinámico → `importlib.util.spec_from_file_location`; no `exec`; RAM: cargar solo módulos activos.

