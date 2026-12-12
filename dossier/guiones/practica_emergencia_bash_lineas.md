# practica_emergencia_bash_lineas — Práctica (bash): contar líneas de un archivo
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Generalizar a `contar.sh` que acepte archivo por argumento y opción `-w` (palabras) / `-c` (caracteres); integrar como herramienta `waix:contar`.
- Componentes: `contar.sh`, `app/commands.py`, `app/shell.py` (ejecutor seguro).
- Pasos para el modelo local de 0,5B:
  1. Reescribir `contar.sh` con `case $1 in -w) wc -w < "$2";; -c) wc -m < "$2";; *) wc -l < "$1";; esac`.
  2. Función `contar_archivo(ruta, modo='lineas')` en `shell.py` que valida ruta (bajo `$HOME`), llama a `subprocess.run(['bash','contar.sh',...], capture_output=True, timeout=5)`.
  3. Registrar comando `contar` en `commands.py` que parsea `waix:contar [-w|-c] <archivo>`.
  4. Test: `contar.sh datos.txt` → `3`; `contar.sh -w datos.txt` → `12`; `contar.sh -c datos.txt` → `60`.
  5. Test de regresión: archivo 10 MB → respuesta <2 s, sin OOM.
- Pruebas: `contar_archivo("datos.txt")` → `"3\n"`; `contar_archivo("datos.txt","palabras")` → `"12\n"`.
- Criterio de terminado: Comando `waix:contar -w datos.txt` en la app muestra "12 palabras"; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → `wc` streamea; batería → timeout 5 s; sin internet → bash local.

