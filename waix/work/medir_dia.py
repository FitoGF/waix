import json,time,re,os,sys
dia=sys.argv[1] if len(sys.argv)>1 else time.strftime("%Y-%m-%d")
E=[]
for l in open(os.path.expanduser("~/.waix/events.jsonl")):
  try: r=json.loads(l)
  except: continue
  t=r.get("ts") or 0
  if isinstance(t,(int,float)) and time.strftime("%Y-%m-%d",time.localtime(t))==dia: E.append(r)
reqs=[];cur=None
for r in E:
  k=r.get("kind");m=str(r.get("msg",""))
  if k=="start": cur={"msg":m[9:],"nube":False,"t":time.strftime("%H:%M",time.localtime(r["ts"]))}; reqs.append(cur)
  elif cur and k=="model" and re.match(r"^[\w.\-/:]+: ",m) and not m.startswith("ruta"): cur["nube"]=True
n=len(reqs);nb=sum(x["nube"] for x in reqs)
print(dia,f"pedidos {n} nube {nb} local {n-nb} ({100*(n-nb)//max(n,1)}%)")
for x in reqs: print(x["t"],"NUBE" if x["nube"] else "local","|",x["msg"][:80].replace("\n"," "))
