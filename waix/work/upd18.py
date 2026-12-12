import json,time
p="/data/data/com.termux/files/home/.waix/equipo/"
e=json.load(open(p+"estado_mentores.json")); g=e.setdefault("grok-bot",{})
g.update(estado="espera",tarea="",actualizado="2026-12-07T18:30:00-03:00",t=time.time())
json.dump(e,open(p+"estado_mentores.json","w"),ensure_ascii=False,indent=1)
u=json.load(open(p+"uso_mentores.json")); x=u["grok_bot"]
x.update(pct_usado=97.7,fuente="consulta de cupo 2026-12-07T17:52:00-03:00",actualizado="2026-12-07T18:30:00-03:00"); u["actualizado"]=x["actualizado"]
json.dump(u,open(p+"uso_mentores.json","w"),ensure_ascii=False,indent=2); print("ok")
