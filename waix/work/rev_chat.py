import json,time,os
t0=time.mktime(time.strptime("2026-11-09 15:30","%Y-%m-%d %H:%M"))
print("== history")
for l in open(os.path.expanduser("~/.waix/history.jsonl"),errors="ignore"):
  try: r=json.loads(l)
  except: continue
  t=r.get("t") or 0
  if not isinstance(t,(int,float)) or t<t0: continue
  ts=time.strftime("%H:%M:%S",time.localtime(t))
  print("\n====",ts,r.get("role"),"src="+str(r.get("src")))
  print(r.get("text","")[:2500])

print("\n\n== eventos")
for l in open(os.path.expanduser("~/.waix/events.jsonl"),errors="ignore"):
  try: r=json.loads(l)
  except: continue
  t=r.get("ts") or 0
  if not isinstance(t,(int,float)) or t<t0: continue
  k=r.get("kind")
  if k in ("start","model","end","error","tool","narra","queue"):
    print(time.strftime("%H:%M:%S",time.localtime(t)), k, str(r.get("msg"))[:200])

print("\n== tiempos")
p=os.path.expanduser("~/waix/work/tiempos.jsonl")
if os.path.exists(p):
  for l in open(p):
    try: r=json.loads(l)
    except: continue
    f=str(r.get("fecha",""))
    if f.startswith("2026-11-09") and len(f)>16 and f[11:16]>="15:30":
      print(r)

print("\n== valoraciones hoy")
p=os.path.expanduser("~/.waix/modulos_uso.jsonl")
for l in open(p):
  try: r=json.loads(l)
  except: continue
  if str(r.get("fecha","")).startswith("2026-11-09") and ("valor" in str(r.get("modulos")) or r.get("modulos")==["(valoración)"]):
    print(r)

print("\n== telegram hoy tarde?")
# posibles logs
for path in [os.path.expanduser("~/.waix/telegram.jsonl"), os.path.expanduser("~/waix/work/telegram.log"),
             os.path.expanduser("~/.waix/notify.jsonl")]:
  if not os.path.exists(path): continue
  print("file",path)
  for l in open(path,errors="ignore"):
    try: r=json.loads(l)
    except:
      if "2026-11-09" in l and ("15:" in l or "16:" in l): print(l[:200]); continue
      continue
    t=r.get("t") or r.get("ts") or 0
    if isinstance(t,(int,float)) and t>=t0:
      print(time.strftime("%H:%M:%S",time.localtime(t)), r.get("tipo") or r.get("kind"), str(r.get("texto") or r.get("msg") or r)[:160])
