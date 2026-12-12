import os,shutil
api=os.path.expanduser("~/waix/bin/waix-api.py")
shutil.copy(api,api+".bak-consejo3-1111")
s=open(api,encoding="utf-8").read()
old='''                    f.write("\\n## mensaje %s de dueño\\n%s\\n" % (hora, t))
            except Exception as e: return self._json(500, {"error": str(e)[:200]})
'''
assert s.count(old)==1
new=old+'''            _avisar_consejo(t, hora)
'''
s=s.replace(old,new)
fn='''
def _avisar_consejo(texto, hora):  # 11/11 17:20: despierta a los mentores (rutina «Consejo en tiempo real»); el enlace lo pega el dueño
    def _env():
        try:
            lin = [l.strip() for l in open(os.path.expanduser("~/.waix/consejo_enlace.txt"), encoding="utf-8") if l.strip()]
        except Exception:
            return
        if not lin or not lin[0].startswith("https://"): return
        auth = lin[1] if len(lin) > 1 else ""
        if auth.lower().startswith("authorization:"): auth = auth.split(":", 1)[1].strip()
        if auth and " " not in auth: auth = "Bearer " + auth
        datos = json.dumps({"de": "dueño", "hora": hora, "texto": texto[:4000]}).encode()
        h = {"Content-Type": "application/json"}
        if auth: h["Authorization"] = auth
        try:
            urllib.request.urlopen(urllib.request.Request(lin[0], data=datos, headers=h, method="POST"), timeout=20).read()
            r = "ok"
        except Exception as e:
            r = type(e).__name__ + " " + str(getattr(e, "code", ""))
        try:
            with open(os.path.expanduser("~/waix/logs/consejo_aviso.log"), "a") as f: f.write("%s %s\\n" % (hora, r))
        except Exception: pass
    import threading
    threading.Thread(target=_env, daemon=True).start()

'''
anchor="class "
i=s.find("\nclass ", 0)
# insert before the handler class definition containing do_POST
j=s.rfind("\nclass ", 0, s.find("def do_POST"))
s=s[:j]+"\n"+fn+s[j:]
open(api,"w",encoding="utf-8").write(s)
print("ok")
