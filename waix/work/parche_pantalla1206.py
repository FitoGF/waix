import re,shutil,os
p=os.path.expanduser("~/waix/bin/reposo.py")
s=open(p,encoding="utf-8").read()
shutil.copy(p,p+".bak-grok-pantalla1206")
a='''    _marcar_ahora(activo=True, slug="ejercicio_local", origen="entrenamiento", titulo="Entrenamiento en reposo",
                  paso="Arrancando sesión de reposo…", modelo="local qwen0.5",'''
b='''    # 06/12 GROK (FitoGF 10:08): slug propio para no mostrar el monólogo viejo de un ejercicio local
    _limpiar_ahora()
    _marcar_ahora(activo=True, slug="ciclo_reposo", origen="entrenamiento", titulo="Reposo: reviso sus pendientes",
                  paso="Arrancando sesión de reposo…", modelo="local qwen0.5",'''
assert s.count(a)==1; s=s.replace(a,b)
a2='''                    if _sg: _narrar_proyecto(_sg, fase="Intento el paso pendiente del proyecto.")
                    r = PR.intento(cancel)
                    if isinstance(r, dict) and (r.get("slug") or _sg):
                        _narrar_proyecto(r.get("slug") or _sg,'''
b2='''                    if _sg: _narrar_proyecto(_sg, fase="Intento el paso pendiente del proyecto.")
                    else: _marcar_ahora(activo=True, slug="proyectos_reposo", origen="tarea", titulo="Proyectos suyos en reposo",
                                        paso="Intento el paso pendiente de un proyecto suyo…",
                                        pensamiento=["Tengo proyectos suyos pendientes: no hago ejercicios al azar.", "Intento el siguiente paso por prioridad."])
                    r = PR.intento(cancel)
                    try:  # 06/12 GROK: sacar el slug real de «Proyecto X paso…» para narrarlo
                        _ms = re.search(r"Proyecto (\\S+) paso", str((r or {}).get("tarea") or ""))
                        if isinstance(r, dict) and not r.get("slug") and _ms: r["slug"] = _ms.group(1)
                    except Exception: pass
                    if isinstance(r, dict) and (r.get("slug") or _sg):
                        _narrar_proyecto(r.get("slug") or _sg,'''
assert s.count(a2)==1, s.count(a2); s=s.replace(a2,b2)
open(p,"w",encoding="utf-8").write(s)
import py_compile; py_compile.compile(p,doraise=True); print("OK parche")
