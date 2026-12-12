import json,collections,time,re,os
def load(cut):
  E=[]
  for l in open(os.path.expanduser("~/.waix/events.jsonl")):
    try: r=json.loads(l)
    except: continue
    t=r.get("ts") or 0
    if not isinstance(t,(int,float)): continue
    if time.strftime("%Y-%m-%d",time.localtime(t))=="2026-11-08" and time.strftime("%H:%M",time.localtime(t))>=cut: E.append(r)
  reqs=[];cur=None
  for r in E:
    k=r.get("kind");m=str(r.get("msg",""))
    if k=="start": cur={"msg":m[9:],"nube":False,"e429":False,"t":time.strftime("%H:%M",time.localtime(r["ts"]))}; reqs.append(cur)
    elif cur:
      if k=="model" and re.match(r"^[\w.\-/:]+: ",m) and not m.startswith("ruta"): cur["nube"]=True
      if k=="error" and "429" in m: cur["e429"]=True
  n=len(reqs);nb=sum(x["nube"] for x in reqs)
  print(cut,f"pedidos {n} nube {nb} local {n-nb} ({100*(n-nb)//max(n,1)}%) 429 {sum(x['e429'] for x in reqs)}")
  return reqs
load("00:00"); load("16:44"); R=load("17:33")
for x in R: print(x["t"],"NUBE" if x["nube"] else "local","|",x["msg"][:90].replace("\n"," "))
