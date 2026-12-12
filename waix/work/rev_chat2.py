import json,time,os
t0=time.mktime(time.strptime("2026-11-09 16:12","%Y-%m-%d %H:%M"))
print("== history")
for l in open(os.path.expanduser("~/.waix/history.jsonl"),errors="ignore"):
  try: r=json.loads(l)
  except: continue
  t=r.get("t") or 0
  if not isinstance(t,(int,float)) or t<t0: continue
  ts=time.strftime("%H:%M:%S",time.localtime(t))
  print("\n====",ts,r.get("role"),"src="+str(r.get("src")))
  print((r.get("text") or "")[:2200])

print("\n\n== eventos start/model/end/tool/error")
for l in open(os.path.expanduser("~/.waix/events.jsonl"),errors="ignore"):
  try: r=json.loads(l)
  except: continue
  t=r.get("ts") or 0
  if not isinstance(t,(int,float)) or t<t0: continue
  k=r.get("kind")
  if k in ("start","model","end","error","tool","narra","queue"):
    print(time.strftime("%H:%M:%S",time.localtime(t)), k, str(r.get("msg"))[:220])

print("\n== tiempos")
p=os.path.expanduser("~/waix/work/tiempos.jsonl")
if os.path.exists(p):
  for l in open(p):
    try: r=json.loads(l)
    except: continue
    f=str(r.get("fecha",""))
    if f>="2026-11-09 16:12":
      print(r)

print("\n== valoraciones")
p=os.path.expanduser("~/.waix/modulos_uso.jsonl")
for l in open(p):
  try: r=json.loads(l)
  except: continue
  f=str(r.get("fecha",""))
  if f>="2026-11-09 16:12" and (r.get("modulos")==["(valoración)"] or "valor" in str(r.get("modulos"))):
    print(r)

print("\n== notify/telegram user?")
for path in [os.path.expanduser("~/.waix/notify.jsonl")]:
  if not os.path.exists(path): continue
  for l in open(path,errors="ignore"):
    try: r=json.loads(l)
    except: continue
    t=r.get("t") or 0
    if isinstance(t,(int,float)) and t>=t0:
      print(time.strftime("%H:%M:%S",time.localtime(t)), r.get("tipo"), str(r.get("texto") or "")[:160])
