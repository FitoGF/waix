# apple_basico — Apple: zsh/bash compatible con macOS y Swift básico (revisión local; prueba en Actions)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir test CI en GitHub Actions para macOS (zsh, Swift) y Windows (PowerShell) que valide sintaxis y ejecución básica.
- Componentes: `hola_mac.zsh`, `hola.swift`, `.github/workflows/apple.yml` (nuevo), `portable.sh` (existente).
- Pasos para el modelo local de 0,5B:
  1. Crear `.github/workflows/apple.yml`: job `macos` con `runs-on: macos-latest`; steps: checkout, `zsh hola_mac.zsh`, `swift hola.swift`.
  2. Crear `hola.ps1` (PowerShell): `Write-Host "hola Windows"`; añadir a workflow job `windows` (`runs-on: windows-latest`).
  3. Añadir `lint_sh.py`: usa `shellcheck -s sh portable.sh` (si instalado) o regex básico para flags GNU; devuelve lista de avisos.
  4. Integrar `lint_sh.py` en workflow como step opcional (no falla).
  5. Actualizar `README.md` con badges de build macOS/Windows.
- Pruebas:
  - Workflow macOS: `zsh hola_mac.zsh` imprime "hola Apple"; `swift hola.swift` imprime "hola Apple".
  - Workflow Windows: `pwsh hola.ps1` imprime "hola Windows".
  - `lint_sh.py` detecta `sed -i` sin sufijo en `portable.sh` → aviso.
- Criterio de terminado: Badges verdes en repo; FitoGF ve en app (panel "Proyectos → apple_basico") estado "CI OK" con enlace a Actions.
- Riesgos y cómo evitarlos: GitHub Actions gratis tienen límites → jobs cortos (<5 min); no instalar herramientas pesadas; cachear `shellcheck` si se usa.

