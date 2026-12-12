import sys,time,os;sys.path.insert(0,os.path.expanduser("~/waix/bin"));import explorador as e
for k in range(4):
  t=time.time();j=e.listar("/storage/emulated/0");print(k,round(time.time()-t,2),"aprox",sum(1 for x in j["items"] if x.get("aprox")), len(j["items"]))
  time.sleep(6)
for x in j["items"]:
  if x["n"] in ("DCIM","Download","Android","Audiobooks","Music"):print(x)
