# localizar.md

## Uso de la nube en `agent()` (waix-api.py)

- `web_search` — línea 727
- `cloud_chat` — línea 731

## Camino a conservar

- **Colmena**: Se conserva el uso de `cloud_chat` (línea 731) porque consulta a varias IAs, cumpliendo con la regla de que la nube se usa solo para la colmena.
- **Descartar**: `web_search` (línea 727) debe eliminarse o reemplazarse por una búsqueda local, ya que no es parte de la colmena ni de la mentoría explícita.
