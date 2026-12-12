import os, shutil, time
p = os.path.expanduser("~/waix/bin/waix-api.py")
w = os.path.expanduser("~/waix/www/index.html")
ts = time.strftime("%Y%m%d%H%M")
shutil.copy(p, p + ".bak_swap" + ts); shutil.copy(w, w + ".bak_swap" + ts)
s = open(p).read()
old = '    out["ram"] = _top("3")[:10]\n'
assert s.count(old) == 1
new = old + '''    # 05/12 13:43 (FitoGF): separar la memoria extra (swap/zram) por app
    try:
        sc = 'for d in /proc/[0-9]*; do v=$(grep VmSwap $d/status 2>/dev/null); [ -n "$v" ] && echo "$(tr "\\\\0" " " < $d/cmdline 2>/dev/null | cut -d" " -f1) $v"; done'
        txt = _herr_sh(s, [sc], 25); sw = {}
        for l in txt.splitlines():
            q = l.split()
            if len(q) < 4 or q[-3] != "VmSwap:" or not q[0]: continue
            try: kb = int(q[-2])
            except Exception: continue
            sw[q[0]] = sw.get(q[0], 0) + kb
        top = sorted([(v, k) for k, v in sw.items() if v >= 5120], reverse=True)[:10]
        out["swap"] = [{"nombre": _app_nombre(k), "id": k, "swap_mb": round(v / 1024), "grupo": _app_grupo(k)} for v, k in top]
    except Exception: out["swap"] = []
'''
s = s.replace(old, new); open(p, "w").write(s)
h = open(w).read()
old2 = "      + L('Memoria (RAM) ahora', d.ram, x => x.ram_mb + ' MB')\n"
assert h.count(old2) == 1
h = h.replace(old2, "      + L('Memoria (RAM) ahora', d.ram, x => x.ram_mb + ' MB')\n      + L('Memoria extra (swap) ahora: apps guardadas fuera de la RAM', d.swap, x => x.swap_mb + ' MB')\n")
open(w, "w").write(h)
print("ok", ts)
