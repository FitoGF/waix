import os,shutil,hashlib
f=os.path.expanduser("~/waix/bin/proyectos.py"); shutil.copy(f,f+".bak-ingles1101")
s=open(f,encoding="utf-8").read()
R=[('f"\\nArchivo actual {archivo}:\\n```','f"\\nCurrent file {archivo}:\\n```'),
('f"Paso {pa[\'id\']}/{len(pr[\'pasos\'])}: {pa[\'tarea\']}\\n\\nProyecto «{pr[\'slug\']}» — pedido: {pr[\'pedido\'][:600]}\\n\\nContexto real:\\n','f"Step {pa[\'id\']}/{len(pr[\'pasos\'])}: {pa[\'tarea\']}\\n\\nProject «{pr[\'slug\']}» — request: {pr[\'pedido\'][:600]}\\n\\nReal context:\\n'),
('"\\nPISTA DEL MENTOR (obligatoria): "','"\\nMENTOR HINT (required): "')]
for a,b in R:
  assert s.count(a)==1,a; s=s.replace(a,b)
open(f,"w",encoding="utf-8").write(s)
print(hashlib.sha256(open(f+".bak-ingles1101","rb").read()).hexdigest()[:12],hashlib.sha256(s.encode()).hexdigest()[:12])
