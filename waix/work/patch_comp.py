
import re,shutil,time
p='/data/data/com.termux/files/home/waix/bin/waix-api.py'
s=open(p,encoding='utf-8').read()
old='''    def _env():
        try:
            lin = [l.strip() for l in open(os.path.expanduser("~/.waix/consejo_enlace.txt"), encoding="utf-8") if l.strip()]'''
assert s.count(old)==1
new='''    def _env():
        # 22/11 FitoGF: Waix avisa directo a COMPOSER si existe ~/.waix/composer_enlace.txt (linea 1 URL https, linea 2 opcional auth); asi GROK no gasta cupo en reenviar
        _comp_ok = False
        if para in ("ambos", "cursor-waix-1", ""):
            try:
                cl = [l.strip() for l in open(os.path.expanduser("~/.waix/composer_enlace.txt"), encoding="utf-8") if l.strip()]
                if cl and cl[0].startswith("https://"):
                    ca = cl[1] if len(cl) > 1 else ""
                    if ca.lower().startswith("authorization:"): ca = ca.split(":", 1)[1].strip()
                    if ca and " " not in ca: ca = "Bearer " + ca
                    ch = {"Content-Type": "application/json"}
                    if ca: ch["Authorization"] = ca
                    cd = json.dumps({"de": "FitoGF", "hora": hora, "para": para, "adjuntos": adjuntos or [], "texto": texto[:4000], "idioma": idioma or "es", "aviso_directo_composer": True}).encode()
                    urllib.request.urlopen(urllib.request.Request(cl[0], data=cd, headers=ch, method="POST"), timeout=20).read()
                    _comp_ok = True
                    cr = "ok"
                else:
                    cr = "sin_enlace"
            except FileNotFoundError:
                cr = "sin_enlace"
            except Exception as e:
                cr = type(e).__name__ + " " + str(getattr(e, "code", ""))
            try:
                with open(os.path.expanduser("~/waix/logs/consejo_aviso.log"), "a") as f: f.write("%s composer %s\\n" % (hora, cr))
            except Exception: pass
        if para == "cursor-waix-1" and _comp_ok:
            return  # COMPOSER ya fue avisado directo; no despertar a GROK
        try:
            lin = [l.strip() for l in open(os.path.expanduser("~/.waix/consejo_enlace.txt"), encoding="utf-8") if l.strip()]'''
shutil.copy(p,p+'.bak-avisocomposer1122')
s=s.replace(old,new)
open(p,'w',encoding='utf-8').write(s)
import py_compile; py_compile.compile(p,doraise=True); print('ok')

