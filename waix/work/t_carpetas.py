import sys,time,os;sys.path.insert(0,os.path.expanduser("~/waix/bin"));import explorador as e
t=time.time();j=e.listar("/storage/emulated/0");print(round(time.time()-t,2), j.get("aviso"))
print("aprox",sum(1 for x in j["items"] if x.get("aprox")), len(j["items"]))
for x in j["items"][:8]:print(x)
t=time.time();j=e.listar("/storage/emulated/0");print("2a",round(time.time()-t,2))
print(e.listar(os.path.expanduser("~/waix/www"))["items"][:3])
