
import json,glob,shutil,os,re
os.chdir(os.path.expanduser("~/waix/bin"))
tot=0
for f in sorted(glob.glob("errores*.json")):
    if ".bak" in f: continue
    d=json.load(open(f))
    if not isinstance(d,list): continue
    vistos={}; out=[]; n=0
    for e in d:
        k=(e.get("pattern") or "").strip() if isinstance(e,dict) else None
        if not k or k not in vistos:
            if k: vistos[k]=e
            out.append(e); continue
        n+=1; base=vistos[k]
        for campo in ("fix","cause"):
            v=e.get(campo)
            if v and v!=base.get(campo):
                alt=base.setdefault(campo+"_alt",[])
                if v not in alt: alt.append(v)
        for kk,v in e.items():
            if kk not in base: base[kk]=v
    if n:
        shutil.copy2(f,f+".bak-grok-dedup1207")
        json.dump(out,open(f+".tmp","w"),ensure_ascii=False,indent=1); json.load(open(f+".tmp")); os.replace(f+".tmp",f)
    print(f,len(d),"->",len(out)); tot+=n
print("unidos",tot)
src=open("local_llm.py").read()
old="def bajar():\n    p = _mio[0]\n    if p and p.poll() is None:\n"
new="def bajar():\n    p = _mio[0]\n    if p and p.poll() is None and procesando():  # 07/12 GROK: otro cliente está a media respuesta; lo descarga el watchdog tras 10 min sin uso\n        p = None\n    if p and p.poll() is None:\n"
if old in src and "07/12 GROK" not in src:
    shutil.copy2("local_llm.py","local_llm.py.bak-grok-bajar1207")
    open("local_llm.py","w").write(src.replace(old,new,1)); print("bajar parcheado")
import py_compile; py_compile.compile("local_llm.py",doraise=True); import importlib,sys; sys.path.insert(0,"."); import local_llm; print("import ok", local_llm.procesando())
