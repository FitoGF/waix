import shutil,py_compile,os
p=os.path.expanduser("~/waix/bin/proyectos.py")
s=open(p).read()
old='''        j = json.loads(_get(f"https://api.stackexchange.com/2.3/search/advanced?order=desc&sort=relevance&site=stackoverflow&tagged={urllib.parse.quote(tag)}&filter=withbody&pagesize=2&q={urllib.parse.quote(err or '')}"))
        it = j.get("items", [])
'''
assert s.count(old)==1, "no encontrado"
new='''        it = []  # 07/12 GROK: DuckDuckGo pide captcha a bots; si la búsqueda exacta no da nada, pruebo el error sin nombres propios
        _gen = re.sub(r"\\s+", " ", re.sub(r"Did you mean.*$|'[^']*'|\\x22[^\\x22]*\\x22|File .*?, line \\d+,?|\\|", " ", err or "")).strip()[:120]
        for _qq in [err or ""] + ([_gen] if _gen and _gen != (err or "") else []):
            j = json.loads(_get(f"https://api.stackexchange.com/2.3/search/advanced?order=desc&sort=relevance&site=stackoverflow&tagged={urllib.parse.quote(tag)}&filter=withbody&pagesize=2&q={urllib.parse.quote(_qq)}"))
            it = j.get("items", [])
            if it: break
'''
shutil.copy(p,p+".bak-grok-sebusca1207")
open(p,"w").write(s.replace(old,new))
try:
    py_compile.compile(p,doraise=True); print("COMPILA OK")
except Exception as e:
    shutil.copy(p+".bak-grok-sebusca1207",p); print("REVERTIDO",e)
