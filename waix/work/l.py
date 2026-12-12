import os,json,time
L=os.path.expanduser("~/.waix/lecciones.md"); t=open(L).read()
new=["- [2026-10-27] (mentor) Antes de editar tu código, leé cómo está hecho (la API usa http.server con class H, NO Flask) y seguí ese mismo patrón.",
"- [2026-10-27] (mentor) Nunca des por listo un cambio de la API sin: python -m py_compile + ~/waix/bin/restart-api.sh + curl al endpoint nuevo. Si falla, revertí con git checkout.",
"- [2026-10-27] (mentor) 'Sé autónomo' o 'mantenimiento' = ejecutar un plan concreto ya y reportar la salida real; no preguntar ni dar solo un informe de estado.",
"- [2026-10-27] (mentor) Tras cada mejora verificada, hacé commit: sh ~/waix/bin/waix-git.sh guardar \"qué cambió\"."]
add=[n for n in new if n.split(") ",1)[1][:40] not in t]
open(L,"a").write(("" if t.endswith("\n") else "\n")+"\n".join(add)+"\n"); print("lecciones +",len(add))
C=os.path.expanduser("~/.waix/casos.jsonl")
cs=[("Integrá una capacidad nueva a la API","1) leer_codigo de waix-api.py para ver el framework (http.server, class H, do_GET/do_POST). 2) Agregar rama 'if self.path.startswith(\"/api/x/\")' siguiendo el patrón. 3) py_compile, restart-api.sh, curl al endpoint y pegar la salida real. 4) Si falla: git checkout. 5) waix-git.sh guardar."),
("Sé autónomo / hacé mantenimiento","Ejecuto ya un plan concreto: revisar servicios (curl /api/status), limpiar backups viejos, compactar logs grandes, verificar que todo sigue en línea y commit. Reporto la salida real de cada paso, sin preguntar.")]
with open(C,"a") as f:
    for p,s in cs: f.write(json.dumps({"ts":int(time.time()),"problema":p,"solucion":s,"fuente":"mentor"},ensure_ascii=False)+"\n")
print("casos +2")
