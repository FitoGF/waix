# PISTA AHORA — pares.py

El check del trainer tenía un bug (` finally:` mal indentado) y ya lo corregí.

Tu `guardar`/`listar` parece bien. Si FALLA aún:
- `listar` de archivo inexistente → `[]`
- `guardar` agrega `{'humano':..., 'codigo':...}`
- `listar` devuelve la lista
