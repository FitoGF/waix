
import os,shutil,sys,time
H=os.path.expanduser("~/waix")
def bak(p):
    shutil.copy2(p,p+".bak-revision1125")
# 1 API
p=H+"/bin/waix-api.py"; s=open(p,encoding="utf-8").read(); bak(p)
a='''                        if _all_ok or _est in ("produccion", "aprobado", "archivado"):
                            slug_ahora = None
                            _ahora_meta = {}
'''
assert s.count(a)==1
b=a+'''                        elif not (_ahora_meta.get("activo") and _ahora_meta.get("slug") == slug_ahora and (time.time() - float(_ahora_meta.get("t") or 0) < 300)):
                            # 25/11 FitoGF: no mostrar «Waix ahora: X» si X está en pausa y no lo está trabajando
                            _pend = [x for x in _pas if x.get("estado") != "ok"]
                            if bool(_pr_now.get("saltar") or _pr_now.get("pausa") or _pr_now.get("detenido_manual") or (_pend and float(_pend[0].get("pausa_hasta") or 0) > time.time())):
                                slug_ahora = None
                                _ahora_meta = {}
'''
s=s.replace(a,b)
a2='''                    if est_p == "archivado" or (_arch_meta and (est_p in ("propuesto", "activo", "") or _revisada)):'''
assert s.count(a2)==1
s=s.replace(a2,'''                    if pr.get("revision_pendiente") and not _mr.get("ok") and est_p != "archivado":
                        bucket = "en_revision"  # 25/11 FitoGF: terminados sin revisar van a En revisión
                    elif est_p == "archivado" or (_arch_meta and (est_p in ("propuesto", "activo", "") or _revisada)):''')
open(p,"w",encoding="utf-8").write(s)
# 2 proyectos.py
p=H+"/bin/proyectos.py"; s=open(p,encoding="utf-8").read(); bak(p)
a='''pr.setdefault("nota_cierre", "todos los pasos ok; sin destino que integrar")
    if not ya_propuesto:'''
assert s.count(a)==1
s=s.replace(a,'''pr.setdefault("nota_cierre", "todos los pasos ok; sin destino que integrar")
    if not ya_propuesto:
        pr["revision_pendiente"] = True  # 25/11 FitoGF: queda En revisión hasta que un mentor lo revise''')
open(p,"w",encoding="utf-8").write(s)
# 3 index.html
p=H+"/www/index.html"; s=open(p,encoding="utf-8").read(); bak(p)
a="""    apple_basico:'Un saludo mínimo para probar scripts en entorno Apple/macOS.'
  };"""
assert s.count(a)==1
s=s.replace(a,"""    apple_basico:'Un saludo mínimo para probar scripts en entorno Apple/macOS.',
    detector_vr:'Recordar objetos: guardar cómo es cada uno y después reconocer cuál se parece más.'
  };""")
a="""  var cut=s.split(/(?<=[.!?])\\s+/)[0] || s;
  if(cut.length<28){"""
assert s.count(a)==1, "cut"
s=s.replace(a,"""  var cut=s.split(/(?<=[.!?])\\s+/)[0] || s;
  // 25/11 FitoGF: si al quitar código quedaron palabras cortadas, no mostrar frases rotas
  if(/\\s[,.;:]|\\s-\\s|\\b(de|a|un|una|con|y|el|la)\\s+(con|que|y|a|un|,)\\b/i.test(cut)){
    return 'Paso actual de '+String(slug||'la tarea').replace(/_/g,' ')+'; abra “Más detalles” para ver qué hace.';
  }
  if(cut.length<28){""")
open(p,"w",encoding="utf-8").write(s)
# 4 marcar proyectos terminados sin revisar
sys.path.insert(0,H+"/bin")
import importlib, proyectos as P
for pr in P.listar():
    if pr.get("slug") in ("avatar_2","auto_obd","voz_garganta_2","android_auto"):
        pr["revision_pendiente"]=True; P.guardar(pr); print("marcado",pr["slug"])
print("ok")
