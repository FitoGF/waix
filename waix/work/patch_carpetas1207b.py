# -*- coding: utf-8 -*-
import os
P = os.path.expanduser("~/waix/bin/explorador.py")
H = os.path.expanduser("~/waix/www/explorador.html")
s = open(P, encoding="utf-8").read()
a = s.index("# 07/12 GROK: tamaño y cantidad"); b = s.index("def listar(ruta):")
helper = '''# 07/12 GROK: tamaño y cantidad de archivos de cada carpeta sin abrirla (FitoGF 13:58)
_CACHE_C = {}
def _info_carpeta(f, limite, tope=20000):
    """c = elementos directos (-1 sin acceso), t = tamaño total, na = elementos sin acceso, aprox = conteo cortado por tiempo."""
    k = _CACHE_C.get(f)
    if k and time.time() - k[0] < 600: return k[1]
    try: dentro = os.listdir(f)
    except Exception: return {"c": -1, "sin_acceso": 1}
    tot, na, vistos, aprox = 0, 0, 0, False
    pila = [f]; fin = min(limite[0], time.time() + 0.25)
    while pila:
        if time.time() > fin or vistos > tope: aprox = True; break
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
    r = {"c": len(dentro), "t": tot, "na": na, "aprox": aprox}
    if not aprox: _CACHE_C[f] = (time.time(), r)
    return r

_PARCIAL = [None]
def acceso_parcial():
    """True si Android le oculta a Termux fotos/videos de otras apps (sin permiso de todos los archivos)."""
    if _PARCIAL[0] is None:
        try:
            cam = os.path.join(SDCARD, "DCIM", "Camera")
            _PARCIAL[0] = os.path.isdir(cam) and not any(os.path.isfile(os.path.join(cam, n)) for n in os.listdir(cam))
        except Exception: _PARCIAL[0] = False
    return _PARCIAL[0]

'''
s = s[:a] + helper + s[b:]
old = '''    return {"ok": True, "ruta": p, "padre": os.path.dirname(p) if p != "/" else None, "items": out[:3000],
            "escribible": escribible(p), "raices": RAICES}'''
assert old in s
s = s.replace(old, '''    r = {"ok": True, "ruta": p, "padre": os.path.dirname(p) if p != "/" else None, "items": out[:3000],
            "escribible": escribible(p), "raices": RAICES}
    if (p == SDCARD or p.startswith(SDCARD + os.sep)) and acceso_parcial():
        r["parcial"] = True
        r["aviso"] = "Android le oculta a Waix las fotos, videos y archivos de otras apps: algunas carpetas pueden verse vacías aunque no lo estén."
    return r''')
open(P, "w", encoding="utf-8").write(s)
h = open(H, encoding="utf-8").read()
a = h.index("function infoC(x)"); b = h.index("\n", a)
h = h[:a] + "function infoC(x){if(x.sin_acceso)return 'carpeta · 🔒 sin acceso';if(x.c===0)return 'carpeta vacía'+(PARCIAL?' (o con archivos ocultos por Android)':'');if(x.c==null)return 'carpeta';return 'carpeta · '+x.c+(x.c==1?' elemento':' elementos')+(x.t||!x.aprox?' · '+(x.aprox?'más de ':'')+tam(x.t):'')+(x.na?' · ⚠️ '+x.na+' sin acceso':'');}var PARCIAL=false;" + h[b:]
open(H, "w", encoding="utf-8").write(h)
print("ok")
