# -*- coding: utf-8 -*-
import os
P = os.path.expanduser("~/waix/bin/explorador.py")
H = os.path.expanduser("~/waix/www/explorador.html")
s = open(P, encoding="utf-8").read()
old = '''    try: dentro = os.listdir(f)
    except Exception: return {"c": -1, "sin_acceso": 1}
    tot, na, vistos, aprox = 0, 0, 0, False'''
assert old in s
s = s.replace(old, '''    if time.time() > limite[0] + 2:
        _encolar(f); return {"aprox": True}
    try: dentro = os.listdir(f)
    except Exception: return {"c": -1, "sin_acceso": 1}
    if not dentro:
        r = {"c": 0, "t": 0, "na": 0, "aprox": False}; _CACHE_C[f] = (time.time(), r); return r
    if time.time() > limite[0]:
        _encolar(f); return {"c": len(dentro), "aprox": True}
    tot, na, vistos, aprox = 0, 0, 0, False''')
old2 = '''    r = {"c": len(dentro), "t": tot, "na": na, "aprox": aprox}
    if not aprox: _CACHE_C[f] = (time.time(), r)
    return r'''
assert old2 in s
s = s.replace(old2, '''    r = {"c": len(dentro), "t": tot, "na": na, "aprox": aprox}
    if not aprox: _CACHE_C[f] = (time.time(), r)
    else: _encolar(f)
    return r

import threading
_COLA, _EN_COLA = [], set(); _EV = threading.Event()
def _encolar(f):
    if f in _EN_COLA: return
    _EN_COLA.add(f); _COLA.append(f); _EV.set()
    if not _HILO[0]:
        _HILO[0] = threading.Thread(target=_trabajar, daemon=True); _HILO[0].start()
_HILO = [None]
def _trabajar():
    """Calcula en segundo plano el tamaño completo de las carpetas grandes (queda en caché 10 min)."""
    while True:
        _EV.wait(60); _EV.clear()
        while _COLA:
            f = _COLA.pop(0)
            try:
                r = _info_carpeta(f, [time.time() + 120], tope=300000)
                if r.get("aprox") is False: pass
            except Exception: pass
            _EN_COLA.discard(f)''')
open(P, "w", encoding="utf-8").write(s)
h = open(H, encoding="utf-8").read()
o = "DATOS=j;RUTA=j.ruta;localStorage.setItem('waix_explorador_ruta',RUTA);pintar();}"
assert o in h
h = h.replace(o, "DATOS=j;RUTA=j.ruta;localStorage.setItem('waix_explorador_ruta',RUTA);pintar();refrescarC(j.ruta,0);}", 1)
o2 = "function pintar(){const j=DATOS;"
h = h.replace(o2, "function refrescarC(r,n){if(n>=6||!DATOS||!DATOS.items.some(x=>x.aprox))return;setTimeout(async()=>{if(RUTA!==r)return;try{const j=await api('/api/explorador/listar?ruta='+encodeURIComponent(r));if(RUTA!==r)return;DATOS=j;pintar();refrescarC(r,n+1);}catch(e){}},4000);}\n" + o2 + "PARCIAL=!!j.parcial;", 1)
open(H, "w", encoding="utf-8").write(h)
print("ok")
