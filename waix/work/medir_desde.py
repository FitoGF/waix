import json,re,os,time,sys
cut=time.mktime(time.strptime(sys.argv[1],"%Y-%m-%d %H:%M"))
reqs=[];cur=None
for l in open(os.path.expanduser("~/.waix/events.jsonl")):
  try: r=json.loads(l)
  except: continue
  t=r.get("ts") or 0
  if not isinstance(t,(int,float)) or t<cut: continue
  k=r.get("kind");m=str(r.get("msg",""))
  if k=="start": cur={"msg":m[9:],"nube":False,"e429":False,"t":time.strftime("%m-%d %H:%M",time.localtime(t))}; reqs.append(cur)
  elif cur:
    if k=="model" and re.match(r"^[\w.\-/:]+: ",m) and not m.startswith("ruta"): cur["nube"]=True
    if k=="error" and "429" in m: cur["e429"]=True
n=len(reqs);nb=sum(x["nube"] for x in reqs)
print(f"desde {sys.argv[1]}: pedidos {n} nube {nb} local {n-nb} ({100*(n-nb)//max(n,1)}%) 429 {sum(x['e429'] for x in reqs)}")
for x in reqs: print(x["t"],"NUBE" if x["nube"] else "local","|",x["msg"][:100].replace("\n"," "))
