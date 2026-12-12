import os
os.chdir(os.path.expanduser("~/waix"))
a=open("bin/waix-api.py",encoding="utf-8").read()
o1='"de": "dueño", "hora": hora'; o2='"\\n## mensaje %s de dueño\\n%s\\n" % (hora, cuerpo.strip()))'
assert a.count(o1)==1 and a.count(o2)==1, (a.count(o1),a.count(o2))
a=a.replace(o1,'"de": "FitoGF", "hora": hora').replace(o2,'"\\n## mensaje %s de FitoGF\\n%s\\n" % (hora, cuerpo.strip()))  # 15/11 pedido de FitoGF: no «dueño»')
open("bin/waix-api.py","w",encoding="utf-8").write(a)
h=open("www/index.html",encoding="utf-8").read()
o3="var der=(m.de=='dueño');"
assert h.count(o3)==1
h=h.replace(o3,"var der=(m.de=='FitoGF'||m.de=='dueño');")
open("www/index.html","w",encoding="utf-8").write(h)
print("ok")
