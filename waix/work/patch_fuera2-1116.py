import os, shutil, re
f = os.path.expanduser("~/waix/bin/waix-api.py")
s = open(f, encoding="utf-8").read()
a = s.index('                elif _r == "ram" and mi:\n                    _w = _stat_kb("VmRSS")')
b = s.index('                elif _r == "swap" and mi.get("SwapTotal"):', a)
s = s[:a] + s[b:]
a = s.index('                elif _r == "disco":\n                    _c2 = globals().get("_DU_CACHE")')
b = s.index('                elif _r == "bat":', a)
s = s[:a] + s[b:]
s = s.replace('if _r in ("cpu", "ram", "swap"): _lin.append("(Android no deja', 'if _r in ("cpu", "swap"): _lin.append("(Android no deja')
compile(s, f, "exec")
shutil.copy(f, f + ".bak-fuera2-1116")
open(f, "w", encoding="utf-8").write(s)
print("ok")
