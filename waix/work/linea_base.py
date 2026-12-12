import json,collections,time,re,os
E=[]
for l in open(os.path.expanduser("~/.waix/events.jsonl")):
  try: r=json.loads(l)
  except: continue
  t=r.get("ts") or 0
  if not isinstance(t,(int,float)): continue
  if time.strftime("%Y-%m-%d",time.localtime(t))=="2026-11-08": E.append(r)
reqs=[];cur=None
for r in E:
  k=r.get("kind");m=str(r.get("msg",""))
  if k=="start": cur={"msg":m[9:],"nube":False,"tools":collections.Counter(),"e429":False}; reqs.append(cur)
  elif cur:
    if k=="model" and re.match(r"^[\w.\-/:]+: ",m) and not m.startswith("ruta"): cur["nube"]=True
    if k=="tool": cur["tools"][re.sub(r"^paso \d+/\d+: ","",m).split(":")[0]]+=1
    if k=="error" and "429" in m: cur["e429"]=True
n=len(reqs);nb=sum(x["nube"] for x in reqs)
print(f"pedidos {n} · nube {nb} ({100*nb//max(n,1)}%) · local {n-nb} ({100*(n-nb)//max(n,1)}%) · con 429 {sum(x['e429'] for x in reqs)}")
def cat(m):
  m=m.lower()
  for c,rx in [("cambiar archivo/config",r"cambi|edit|modific|agreg|quita|elimin|borra|deja ~|apaga|activa|index\.html|bot[oó]n|modal|corrige"),("revisar/diagnosticar",r"revis|diagn|verific|estado|por qu|log\b|error|pista"),("crear programa/proyecto",r"crea|program|proyecto|script|juego|implement"),("pregunta/charla",r"\?|qu[eé] |c[oó]mo |qui[eé]n")]:
    if re.search(rx,m): return c
  return "otro"
print(collections.Counter(cat(x["msg"]) for x in reqs if x["nube"]).most_common())
T=collections.Counter();[T.update(x["tools"]) for x in reqs if x["nube"]];print("herramientas:",T.most_common(6))
for x in reqs:
  if x["nube"]: print("-",cat(x["msg"]),"|",x["msg"][:80].replace("\n"," "))
