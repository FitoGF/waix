# windows_scripts — Windows: PowerShell/batch y C++ portátil (solo revisión local; prueba en Actions)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir script PowerShell que valida sintaxis de los 3 archivos y test en GitHub Actions (workflow YAML).
- Componentes: `hola_win.ps1`, `hola_win.bat`, `rutas.cpp` (existentes), `validate_win.ps1` (nuevo), `.github/workflows/win.yml` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `validate_win.ps1`: `pwsh -Command "Get-Content hola_win.ps1 | ForEach-Object { if ($_ -match 'Write-Output') { exit 0 } } exit 1"`; similar para `.bat` (busca `echo hola Windows`); `g++ -std=c++17 -fsyntax-only rutas.cpp 2>&1 | Out-Null; if ($LASTEXITCODE) { exit 1 }`.
  2. `win.yml`: `on: [push, pull_request]`; `jobs: validate: runs-on: windows-latest; steps: - uses: actions/checkout@v4 - run: pwsh validate_win.ps1`.
  3. `test_local_ps1() -> bool`: `subprocess.run(["pwsh","validate_win.ps1"], capture_output=True).returncode==0` (si pwsh dispo en Termux vía proot, sino skip).
  4. `test_sintaxis_cpp() -> bool`: `g++ -std=c++17 -fsyntax-only rutas.cpp` returncode 0.
  5. `generar_badge() -> str`: markdown `![Windows](https://github.com/.../workflows/Windows/badge.svg)`.
- Pruebas: sintaxis C++ OK; workflow YAML válido (yamllint).
- Criterio de terminado: Backstage "🪟 Windows" botón "🧪 Validar local" → "C++ OK, PS1 OK (o skip), BAT OK"; badge markdown mostrado.
- Riesgos y cómo evitarlos: RAM — nulo; batería — test local <2 s; sin internet — validación local; Actions corre en nube (permitido para compilar).

