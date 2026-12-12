import re,shutil,time
p='/data/data/com.termux/files/home/waix/bin/turno_gemini.py'
shutil.copy(p,p+'.bak-mentor1111')
s=open(p).read()
s=s.replace('POLITICA, REG = f"{B}/gemini_politica.toml"','POLITICA, REG = f"{B}/gemini_politica_mentor.toml"')
s=s.replace('NOMBRE, MAX_DIA, MAX_TURNO, TIEMPO = "gemini-waix-1", 2, 2, 240','NOMBRE, MAX_DIA, MAX_TURNO, TIEMPO = "gemini-waix-1", 2, 2, 1200')
old=s[s.index('Puedes LEER archivos'):s.index('Responde SOLO con este formato')]
new='''Eres MENTOR, igual que grok-bot y cursor-waix-1. En este turno puedes y debes ACTUAR:
- Leer archivos de ~/waix y ~/.waix (código, logs en ~/waix/work, proyectos ~/.waix/entrenamiento/proyectos/*.json).
- Correr comandos de Waix con run_shell_command: python ~/waix/bin/*.py (p. ej. retencion_eval.py, ejercicios,
  consulta.py, hormiga), ps, tail, grep, ls, cat, cp, git status/diff/log. Comprueba tú mismo por qué falla Waix.
- Crear ejercicios o desafíos nuevos y corregir archivos de proyectos de Waix con write_file o replace,
  SIEMPRE haciendo antes `cp archivo archivo.bak-gemini$(date +%m%d%H%M)`.
- Agregar entradas al diccionario o a errores.json solo copiando a un temporal, editándolo y luego con cp.
Prohibido (la política lo bloquea): borrar, mover, instalar, red, sudo/su, git push/commit, pkill/pgrep/killall;
matar procesos solo con `kill <PID exacto>` y solo si es un proceso de Waix trabado que comprobaste. No toques
modelos, LoRA activo, waix-api.py, watchdog ni reposo. No leas secretos. Máximo ~15 minutos de trabajo.
No escribas en canal.md ni para_mentor.md: el script agrega tu CANAL y tus PISTAS.

Al terminar, cuenta en CANAL qué comprobaste, qué ejecutaste y qué cambiaste (con rutas y .bak).
'''
s=s.replace(old,new)
open(p,'w').write(s)
print('ok')
