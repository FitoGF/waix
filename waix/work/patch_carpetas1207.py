# -*- coding: utf-8 -*-
import os, re, shutil, time
P = os.path.expanduser("~/waix/bin/explorador.py")
H = os.path.expanduser("~/waix/www/explorador.html")
shutil.copy2(P, P + ".bak-grok-carpetas1207"); shutil.copy2(H, H + ".bak-grok-carpetas1207")
s = open(P, encoding="utf-8").read()
old = '''            st = os.stat(f); d = os.path.isdir(f)
            out.append({"n": n, "d": d, "t": 0 if d else st.st_size, "m": int(st.st_mtime)})'''
new = '''            st = os.stat(f); d = os.path.isdir(f)
            it = {"n": n, "d": d, "t": 0 if d else st.st_size, "m": int(st.st_mtime)}
            if d: it.update(_info_carpeta(f, limite))
            out.append(it)'''
assert old in s
s = s.replace(old, new)
s = s.replace('''    out = []
    try: nombres = os.listdir(p)''', '''    out = []; limite = [time.time() + 2.5]
    try: nombres = os.listdir(p)''', 1)
helper = '''
# 07/12 GROK: tamaño y cantidad de archivos de cada carpeta sin abrirla (FitoGF 13:58)
def _info_carpeta(f, limite, tope=20000):
    """Devuelve c (elementos directos), t (tamaño total), na (sin acceso), aprox (si se cortó por tiempo)."""
    try: dentro = os.listdir(f)
    except PermissionError: return {"c": -1, "sin_acceso": 1}
    except Exception: return {"c": -1, "sin_acceso": 1}
    tot, na, vistos, aprox = 0, 0, 0, False
    pila = [f]
    while pila:
        if time.time() > limite[0] or vistos > tope: aprox = True; break
        q = pila.pop()
        try: it = os.scandir(q)
        except Exception: na += 1; continue
        with it:
            for e in it:
                vistos += 1
                try:
                    if e.is_dir(follow_symlinks=False): pila.append(e.path)
                    elif e.is_file(follow_symlinks=False): tot += e.stat(follow_symlinks=False).st_size
                except Exception: na += 1
    return {"c": len(dentro), "t": tot, "na": na, "aprox": aprox}
'''
s = s.replace("def listar(ruta):", helper + "\ndef listar(ruta):", 1)
open(P, "w", encoding="utf-8").write(s)
h = open(H, encoding="utf-8").read()
oldh = "(x.d?'carpeta':tam(x.t))"
assert oldh in h
h = h.replace(oldh, "(x.d?infoC(x):tam(x.t))")
fn = "function infoC(x){if(x.sin_acceso)return 'carpeta · 🔒 sin acceso';if(x.c===0)return 'carpeta vacía';if(x.c==null)return 'carpeta';return 'carpeta · '+x.c+(x.c==1?' elemento':' elementos')+' · '+(x.aprox?'más de ':'')+tam(x.t)+(x.na?' · ⚠️ '+x.na+' sin acceso':'');}\n"
i = h.index("<script>") + len("<script>")
h = h[:i] + "\n" + fn + h[i:]
open(H, "w", encoding="utf-8").write(h)
print("ok")
