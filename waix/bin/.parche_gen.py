import os,shutil,py_compile
p=os.path.expanduser("~/waix/bin/proyectos.py"); s=open(p).read()
o=r"File .*?, line \d+,?|"; n=r"File .*?, line \d+,?(?: in \w+)?|"
assert s.count(o)==1; s2=s.replace(o,n); open(p,"w").write(s2)
try: py_compile.compile(p,doraise=True); print("OK")
except Exception as e: open(p,"w").write(s); print("REV",e)
