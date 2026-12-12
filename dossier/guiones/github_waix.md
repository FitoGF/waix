# github_waix — Mi GitHub
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (9/9 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir verificación de llave expirada, rotación automática y test de conectividad programado.
- Componentes: `~/.ssh/id_ed25519_github`, `~/.ssh/config`, `paso_llave.sh`, `paso_ssh.sh`, `paso_git.sh`, `github_llave.txt`, `historia_gh.txt`.
- Pasos para el modelo local de 0,5B:
  1. Crear `verificar_llave.py` con `expira_en_dias(ruta_privada) -> int`: lee `ssh-keygen -l -f` y calcula días desde creación (asumir 1 año máx).
  2. Crear `rotar_llave.sh`: si `expira_en_dias < 30`, genera nueva llave, actualiza `config`, sube pública a `github_llave.txt` y avisa por Telegram.
  3. Añadir `test_conectividad.py` con `ssh_ok() -> bool`: `ssh -T -o BatchMode=yes -o ConnectTimeout=5 git@github.com`.
  4. Programar en `watchdog.sh`: `test_conectividad.py` cada 6h, `rotar_llave.sh` cada lunes 03:00.
  5. En `paso_historia.sh`, añadir filtro por autor `Waix` y formato `YYYY-MM-DD <hash> <msg>`.
- Pruebas:
  - `verificar_llave.py` con llave nueva → `> 300`.
  - `ssh_ok()` → `True` si GitHub responde "Hi Waix!".
  - `rotar_llave.sh` (simulado con llave vieja) → genera nueva, actualiza archivos.
  - `paso_historia.sh` → `historia_gh.txt` tiene líneas ordenadas.
- Criterio de terminado: `waix github-status` muestra días para expiración y último test SSH; FitoGF ve en app (Ajustes → GitHub) estado "Conectado" y botón "Rotar llave".
- Riesgos y cómo evitarlos: `ssh-keygen` no disponible → fallback a `stat` en archivo; red caída → `ssh_ok` reintenta 3 veces con backoff.

