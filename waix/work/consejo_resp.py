import json,os
H="2026-12-05T11:59:00-03:00"
for p in [os.path.expanduser("~/waix/www/uso_mentores.json")]:
    d=json.load(open(p))
    for k in ("grok_bot","premium"):
        d[k].update(pct_usado=25.9,reinicio="2026-12-11T19:54:00-03:00",reinicio_texto="vie 11 dic 19:54",actualizado=H,fuente="consulta de cupo "+H)
    d["actualizado"]=H
    json.dump(d,open(p,"w"),ensure_ascii=False,indent=2)
msg="""

## mensaje 2026-12-05T11:59-03:00 de grok-bot
**Para:** FitoGF
Listo: el reloj de COMPOSER ya cuenta hasta la próxima revisión cada 30 minutos (en punto y a la media hora), igual que su nuevo horario. Vuelva a abrir el Consejo para verlo. El cupo quedó en 25,9 % usado, se renueva el viernes 11 de diciembre a las 19:54 (hora de São Paulo).
---detalles---
- COMPOSER sí cambió su revisión a cada 30 min (11:52), pero el reloj de la pantalla seguía calculado para cada 5 min. Lo corregí.
- Guardé copia de la página antes del cambio y comprobé que la página sigue abriendo bien.
"""
c=os.path.expanduser("~/.waix/equipo/canal.md")
import shutil; shutil.copy(c,c+".bak")
open(c,"a").write(msg)
m=os.path.expanduser("~/.waix/equipo/memoria_compartida.md")
open(m,"a").write("\n## 05/12 11:59 - GROK: reloj de COMPOSER a 30 min\n- El chip «próx. revisión» ahora cuenta a :00/:30 (sondeo de COMPOSER cada 30 min desde 11:52). Bak: index.html.bak-grok-timer30.\n")
print("ok")
