import os,shutil
H=os.path.expanduser
p=H("~/waix/modulos/local_rutas.py"); shutil.copy2(p,p+".bak-diaglora2111")
s=open(p).read()
old='''    try: lo = json.loads(_sh("curl -s -m3 http://127.0.0.1:8080/lora-adapters") or "[]"); lo = os.path.basename(lo[0]["path"]) if lo else "ninguno"
    except Exception: lo = "?"
'''
new='''    try:
        raw = _sh("curl -s -m8 http://127.0.0.1:8080/lora-adapters", t=10).strip()
        if raw: lo = json.loads(raw); lo = os.path.basename(lo[0]["path"]) if lo else "ninguno"
        else:  # diaglora 11/11: llama-server ocupado (-np 1) no contesta; leo el --lora de su línea de comando
            ll = [l for l in ps.splitlines() if "llama-server" in l and "grep" not in l]
            m = re.search(r"--lora\\s+(\\S+)", ll[0]) if ll else None
            lo = (os.path.basename(m.group(1)) + " (según el proceso; el servidor estaba ocupado)") if m else ("ninguno" if ll else "sin modelo cargado")
    except Exception: lo = "?"
'''
assert s.count(old)==1; s=s.replace(old,new); open(p,"w").write(s)
p=H("~/waix/bin/retencion_eval.py"); shutil.copy2(p,p+".bak-mant2111")
s=open(p).read()
old='''lo protegería; os.makedirs(fx, exist_ok=True)
'''
new='''lo protegería
    os.makedirs(fx, exist_ok=True)  # 11/11 21h: estaba dentro del comentario; sin la carpeta el caso daba «No such file»
'''
assert s.count(old)==1; s=s.replace(old,new); open(p,"w").write(s)
import py_compile; py_compile.compile(H("~/waix/modulos/local_rutas.py"),doraise=True); py_compile.compile(p,doraise=True)
import sys; sys.path.insert(0,H("~/waix/modulos")); import local_rutas
print([l for l in local_rutas.diagnostico().splitlines() if "LoRA" in l])
