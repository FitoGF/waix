import json,os,re,shutil
H=os.path.expanduser; B=H("~/waix/bin"); C=H("~/.waix/entrenamiento/lora_local_candidatos.jsonl")
for f in [B+"/yo_estado.py",B+"/lora_v2_preguntas.json",B+"/diccionario_normas.json",C]: shutil.copy2(f,f+".bak-creador")
s=open(B+"/yo_estado.py").read()
s=s.replace('"Soy Waix, el asistente y cuerpo digital de FitoGF (FitoGF). Vivo','"Soy Waix, el asistente y cuerpo digital de FitoGF (FitoGF), mi creador y dueño. Vivo')
s=s.replace('"Mi mentor revisa y aprueba mis proyectos;','"El mentor es el asistente que revisa mis proyectos y me deja pistas (no es FitoGF);')
open(B+"/yo_estado.py","w").write(s)
OK="FitoGF (FitoGF) es mi creador y dueño. El mentor es el asistente que revisa mis proyectos y me deja pistas."
P=json.load(open(B+"/lora_v2_preguntas.json")); n=0
for p in P:
  if "me guía con mentoría" in p.get("ref",""): p["ref"]=OK; n+=1
json.dump(P,open(B+"/lora_v2_preguntas.json","w"),ensure_ascii=False,indent=1)
D=json.load(open(B+"/diccionario_normas.json"))
for e in D:
  if e["name"]=="dueño" and "creador" not in e["does"]: e["does"]="FitoGF (FitoGF) es mi creador y dueño. "+e["does"]
  if e["name"]=="mentor" and "no es FitoGF" not in e["does"]: e["does"]="El mentor es el asistente (no es FitoGF) que revisa mi trabajo y me deja pistas."+e["does"].split("me deja pistas.",1)[-1]
  if e["name"]=="identidad" and "creador" not in e["does"]: e["does"]=e["does"].replace("de FitoGF (FitoGF).","de FitoGF (FitoGF), mi creador y dueño.")
json.dump(D,open(B+"/diccionario_normas.json","w"),ensure_ascii=False,indent=1)
RX=re.compile(r"(?i)(fitogf|FitoGF)[^\"]{0,40}mentor|mentor[^\"]{0,20}(fitogf|FitoGF)")
L=[];m=0
for l in open(C,encoding="utf-8"):
  r=json.loads(l)
  if RX.search(r["messages"][-1]["content"]) and not r.get("descartado"): r["descartado"]="identidad incorrecta: FitoGF es creador y dueño, no mentor"; m+=1
  L.append(json.dumps(r,ensure_ascii=False))
open(C,"w",encoding="utf-8").write("\n".join(L)+"\n")
print("refs",n,"candidatos descartados",m)
