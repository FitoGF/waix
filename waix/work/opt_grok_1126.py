
import os,sys,time,glob,json
sys.path.insert(0,os.path.expanduser("~/waix/bin"))
import mantenimiento as M
W=os.path.expanduser("~/waix"); dia=time.strftime("%Y%m%d"); now=time.time()
items=[]
for f in glob.glob(W+"/www/tts/*"):
    if os.path.isfile(f) and now-os.path.getmtime(f)>2*86400: items.append((f,"cache de voz vieja (se rehace al tocar 🔊)"))
for d in ["2026-11-19","2026-11-20","2026-11-21","2026-11-22","2026-11-23"]:
    p=W+"/sandbox/"+d
    if os.path.isdir(p): items.append((p,"sandbox fechado viejo"))
for f in glob.glob(W+"/www/*.bak*")+glob.glob(W+"/bin/*.bak*"):
    if os.path.isfile(f) and now-os.path.getmtime(f)>3*86400: items.append((f,"respaldo .bak de más de 3 días"))
r=W+"/work/proyecto_detector_vr/rasco.json.json"
if os.path.isfile(r) and os.path.getsize(r)==0: items.append((r,"JSON vacío"))
n=0; b=0; err=[]
for o,mot in items:
    try:
        sz=M._tam(o); q=M._dest(dia,os.path.basename(o)); M.shutil.move(o,q)
        M._indice(dia,{"tipo":"mover","origen":o,"motivo":"optimizar GROK 26/11: "+mot,"bytes":sz,"destino":q,"t":time.strftime("%Y-%m-%d %H:%M:%S")})
        n+=1; b+=sz
    except Exception as e: err.append(str(e)[:120])
M._log(f"optimizar GROK 26/11: {n} cosas a papelera/{dia} ({b/1048576:.1f} MB), errores {len(err)}")
print(n, round(b/1048576,1), err[:3])

