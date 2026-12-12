
import re,shutil,sys
p="maestria.py"; s=open(p).read()
old='    msgs = [{"role": "system", "content": SYS.format(fmt=N["fmt"])}, {"role": "user", "content": user}]\n    ok, det, nuevo = False, "cancelado", ""'
assert s.count(old)==1, "no ancla"
new='''    try:  # 26/11 (FitoGF: «ir desnudo a la batalla»): mochila = mirar mis diccionarios ANTES del primer intento
        import consulta as _CQ; _mo = _CQ.para_pedido_lang(N["tarea"], N["fmt"], N["tarea"], N["archivo"], 250)
        if _mo: user += "\\nMi mochila (lo que ya sé de mis diccionarios para esta tarea):\\n" + _mo
    except Exception: pass
''' + old
shutil.copy2(p,p+".bak-mochila1126"); open(p,"w").write(s.replace(old,new))
import importlib; sys.path.insert(0,"."); import maestria, consulta
for nv,N in maestria.NIVELES.items():
    print(nv, repr(consulta.para_pedido_lang(N["tarea"], N["fmt"], N["tarea"], N["archivo"], 250)[:200]))

