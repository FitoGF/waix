import sys,os,json; sys.path.insert(0,os.path.expanduser("~/waix/bin"))
import proyectos as P
L=P.listar(); n=len([f for f in os.listdir(P.PDIR) if f.endswith(".json")]); print("listar",len(L),"de",n)
pr=next(p for p in L if p["slug"]=="programar_bloques"); pa=next(x for x in pr["pasos"] if x["estado"]=="pendiente")
e=f"Step {pa['id']}/{len(pr['pasos'])}: {pa['tarea']}\n\nProject «{pr['slug']}» — request: {pr['pedido'][:600]}\n\nReal context:\n{pa['contexto'][:1200]}\n"
pm=P._pistas_mentor(pr["slug"],pa["id"]); e+="\nMENTOR HINT (required): "+pm[-1]+"\n"
f=os.path.join(P._wd(pr),pa["archivo"]); a=open(f).read() if os.path.exists(f) else ""
u=P._armar_user(P.SYS.format(fmt="python")+P.CUPOS_SYS,e,a,pa["archivo"],"",[],700)
print(u[:1500]); print("...pos hint",u.find("MENTOR HINT"),"pos code",u.find("Current file"),"len",len(u))
