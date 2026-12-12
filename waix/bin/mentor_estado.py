#!/usr/bin/env python3
"""Actualiza ~/.waix/equipo/estado_mentores.json (mentores: grok-bot / cursor-waix-1).
Uso:
  mentor_estado.py cursor-waix-1 trabajando "Tarea" "Paso"
  mentor_estado.py grok-bot espera
  mentor_estado.py cursor-waix-1 esperando_ok "APK 1.13" "Falta adb"
Estados: trabajando | espera | esperando_ok
"""
import json, sys, os
from datetime import datetime, timezone, timedelta
SP=timezone(timedelta(hours=-3))
PATH=os.path.expanduser("~/.waix/equipo/estado_mentores.json")
MENTORS=("grok-bot","cursor-waix-1")
ESTADOS=("trabajando","espera","esperando_ok")

def now():
  return datetime.now(SP).strftime("%Y-%m-%dT%H:%M:%S-03:00")

def load():
  try:
    with open(PATH, encoding="utf-8") as f: return json.load(f)
  except Exception:
    return {m:{"estado":"espera","tarea":"","inicio":"","ultimo_paso":"","actualizado":now()} for m in MENTORS}

def main():
  if len(sys.argv)<3:
    print(__doc__); return 2
  ment, est = sys.argv[1], sys.argv[2]
  if ment not in MENTORS or est not in ESTADOS:
    print("mentor u estado inválido"); return 2
  tarea = sys.argv[3] if len(sys.argv)>3 else ""
  paso = sys.argv[4] if len(sys.argv)>4 else ""
  d=load()
  cur=d.get(ment) or {}
  ts=now()
  if est=="trabajando":
    if cur.get("estado")!="trabajando" or not cur.get("inicio"):
      cur["inicio"]=ts
    if tarea: cur["tarea"]=tarea[:200]
    if paso: cur["ultimo_paso"]=paso[:240]
  elif est=="esperando_ok":
    if tarea: cur["tarea"]=tarea[:200]
    if paso: cur["ultimo_paso"]=paso[:240]
    if not cur.get("inicio"): cur["inicio"]=ts
  else:  # espera
    cur["tarea"]=tarea[:200] if tarea else ""
    cur["ultimo_paso"]=paso[:240] if paso else ""
    cur["inicio"]=""
  cur["estado"]=est
  cur["actualizado"]=ts
  d[ment]=cur
  os.makedirs(os.path.dirname(PATH), exist_ok=True)
  with open(PATH,"w",encoding="utf-8") as f:
    json.dump(d,f,ensure_ascii=False,indent=2)
    f.write("\n")
  # 18/11 FitoGF: al trabajar, refrescar cupo estimado de cursor-waix-1
  try:
    if ment == "cursor-waix-1":
      import subprocess as _sp
      _bump = "0.08" if est == "trabajando" else ("0.03" if est == "espera" else "0.02")
      _sp.run([os.path.expanduser("~/waix/bin/uso_cursor_estimado.py"), "--bump", _bump],
              capture_output=True, timeout=15)
    else:
      _sp = __import__("subprocess")
      _sp.run([os.path.expanduser("~/waix/bin/uso_cursor_estimado.py")], capture_output=True, timeout=15)
  except Exception:
    pass
  print(json.dumps(cur, ensure_ascii=False))
  return 0

if __name__=="__main__":
  raise SystemExit(main())
