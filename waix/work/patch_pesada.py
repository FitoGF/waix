
import re,shutil,os,time
H=os.path.expanduser
b=H("~/waix/bin")
for f in ("waix-api.py","reposo.py"): shutil.copy(f"{b}/{f}", f"{b}/{f}.bak-grok-pesada1205")
p=f"{b}/waix-api.py"; s=open(p,encoding="utf-8").read()
helper='''
def _ui_toque(h, metodo):  # 05/12 GROK: FitoGF 13:20 app pesada -> el reposo se aparta mientras FitoGF usa la app (no solo el chat)
    try:
        if "Mozilla" not in (h.headers.get("User-Agent") or ""): return
        pth = h.path.split("?")[0]
        if metodo == "POST" or pth in ("/", "/index.html"):
            with open(os.path.expanduser("~/waix/work/ui_activo.last"), "w") as _f: _f.write(str(time.time()))
    except Exception: pass
'''
assert "_ui_toque" not in s
i=s.index("class ", s.index("HIST = "))
s=s[:i]+helper.lstrip("\n")+"\n"+s[i:]
s=s.replace("    def do_GET(self):\n","    def do_GET(self):\n        _ui_toque(self, 'GET')\n",1)
s=s.replace("    def do_POST(self):\n","    def do_POST(self):\n        _ui_toque(self, 'POST')\n",1)
open(p,"w",encoding="utf-8").write(s)
p=f"{b}/reposo.py"; s=open(p,encoding="utf-8").read()
old="def ultima_actividad_usuario():\n"
new='''def ultima_actividad_usuario():  # 05/12 GROK: también cuenta toques en la app (ui_activo.last)
    try: ui = float(open(H("~/waix/work/ui_activo.last")).read().strip() or 0)
    except Exception: ui = 0
    return max(ui, _ultima_actividad_chat())
def _ultima_actividad_chat():
'''
assert s.count(old)==1; s=s.replace(old,new,1); open(p,"w",encoding="utf-8").write(s)
print("ok")
