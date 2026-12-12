
import re,shutil,os
H=os.path.expanduser
W=H("~/waix")
for f in ["bin/mis_proyectos.py","bin/revision_auto.py","www/index.html"]:
    shutil.copy2(f"{W}/{f}", f"{W}/{f}.bak-autouso1125")
# 1 mis_proyectos
p=f"{W}/bin/mis_proyectos.py"; s=open(p).read()
s=s.replace('''        if not uso and "index.html" in arch:
            uso = {"tipo": "web", "url": "/proyecto/%s/index.html" % slug, "texto": "Abrir"}
''','''        if not uso: uso = detectar_uso(slug, wd, arch)
''')
s+='''

def detectar_uso(slug, wd=None, arch=None):
    """Busca sola una forma de usar el proyecto (FitoGF 25/11: que Waix los coloque solo)."""
    if arch is None:
        pr = _pr(slug)
        if not pr: return None
        wd = _wd(pr); arch = _archivos(wd)
    if "index.html" in arch:
        return {"tipo": "web", "url": "/proyecto/%s/index.html" % slug, "texto": "Abrir", "auto": True}
    apk = [f for f in arch if f.lower().endswith(".apk")]
    if apk:
        return {"tipo": "apk", "url": "/proyecto/%s/%s" % (slug, apk[0]), "texto": "Bajar e instalar", "auto": True}
    html = [f for f in arch if f.lower().endswith(".html")]
    if html:
        return {"tipo": "web", "url": "/proyecto/%s/%s" % (slug, html[0]), "texto": "Abrir", "auto": True}
    return None

def registrar(slug):
    """Al terminar un proyecto: si tiene forma de uso, la anota en mis_proyectos_uso.json."""
    usos = _usos()
    if slug in usos: return usos[slug]
    u = detectar_uso(slug)
    if not u: return None
    u = dict(u, t=time.time())
    usos[slug] = u
    tmp = USO_F + ".tmp"
    json.dump(usos, open(tmp, "w"), ensure_ascii=False, indent=1); os.replace(tmp, USO_F)
    return u
'''
open(p,"w").write(s)
# 2 revision_auto
p=f"{W}/bin/revision_auto.py"; s=open(p).read()
old='''            pr.setdefault("completado_t", time.time())
'''
assert s.count(old)==1
s=s.replace(old, old+'''            try:
                import mis_proyectos as _MP; _MP.registrar(s)
            except Exception: pass
''')
open(p,"w").write(s)
# 3 index.html
p=f"{W}/www/index.html"; s=open(p).read()
m=re.search(r'\n\s*<button type="button" id="btnAvatarFlot"[^\n]*</button>', s); assert m
s=s.replace(m.group(0),"",1)
old='<b id="mpTitulo" style="flex:1">📦 Mis proyectos</b>'
assert s.count(old)==1
s=s.replace(old, old+'<button type="button" id="btnAvatarFlot" class="chip" onclick="event.stopPropagation(); abrirAvatarFlotante();" title="Avatar flotante" style="border:1px solid rgba(251,191,36,.45); background:rgba(251,191,36,.12); color:#fde68a;">Avatar</button>')
open(p,"w").write(s)
print("ok")
