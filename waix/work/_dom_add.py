
import json,sys,os,time
p=os.path.expanduser("~/.waix/entrenamiento/proyectos/juego_domino.json")
d=json.load(open(p))
assert len(d["pasos"])==2, len(d["pasos"])
st=json.load(sys.stdin)
for s in st:
    d["pasos"].append({"id":s["id"],"tarea":s["tarea"],"archivo":"domino.py","fmt":"python","check":{"tipo":"py_func","prueba":s["prueba"]},"estado":"pendiente","racha":0,"pistas_dadas":0,"intentos":0,"pistas":[]})
d["estado"]="activo"
for k in ("completado_t","nota_cierre","sin_uso"): d.pop(k,None)
d["revision_pendiente"]=False
d["nota_mentor"]+=" | 2026-12-12T12:10-03:00 GROK: FitoGF señaló que 2 reglas no son un juego. Vuelve a 'activo' con pasos 3-7 (repartir, colocar, jugadas, ganador, partida automática). Hecho = se puede jugar una partida de punta a punta. Fase 2 después: tablero dibujado y jugar contra Waix."
json.dump(d,open(p,"w"),ensure_ascii=False,indent=1)
open(os.path.expanduser("~/waix/work/proyecto_juego_domino/STATUS"),"w").write("activo\n")
print("ok", len(d["pasos"]), d["estado"])

