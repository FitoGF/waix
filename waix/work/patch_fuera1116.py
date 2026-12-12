import os, shutil
f = os.path.expanduser("~/waix/bin/waix-api.py")
s = open(f, encoding="utf-8").read()
old = '            return self._json(200, {"r": _r, "lineas": _lin})\n        if self.path.startswith("/api/recursos"):'
assert s.count(old) == 1, "marca no encontrada"
new = '''            try:  # 16/11 11:27 (pedido de FitoGF): mostrar también el uso fuera de Waix
                _mis = [p for p in os.listdir("/proc") if p.isdigit()]
                def _stat_kb(_campo):
                    _tot = 0
                    for _p in _mis:
                        try:
                            for _l in open("/proc/%s/status" % _p):
                                if _l.startswith(_campo + ":"): _tot += int(_l.split()[1]); break
                        except Exception: pass
                    return _tot
                def _ticks():
                    _tot = 0
                    for _p in _mis:
                        try:
                            _s = open("/proc/%s/stat" % _p).read(); _s = _s[_s.rfind(")") + 2:].split(); _tot += int(_s[11]) + int(_s[12])
                        except Exception: pass
                    return _tot
                _fl = []
                if _r == "cpu":
                    _a = _ticks(); _t.sleep(0.5); _b2 = _ticks()
                    _wc = (_b2 - _a) / float(os.sysconf("SC_CLK_TCK") or 100) / 0.5
                    _nuc = os.cpu_count() or 8
                    _l1 = float(_sp.run(["uptime"], capture_output=True, text=True, timeout=3).stdout.split("load average:")[1].split(",")[0])
                    _fl.append("• Waix (con Termux): usa ahora unos %.1f de %d núcleos" % (_wc, _nuc))
                    _fl.append("• Fuera de Waix (Android y otras apps): carga aproximada de %.1f núcleos" % max(0.0, _l1 - _wc))
                elif _r == "ram" and mi:
                    _w = _stat_kb("VmRSS") / 1048576; _u = G("MemTotal") - G("MemAvailable")
                    _fl.append("• Waix (con Termux): %.1f GB" % _w)
                    _fl.append("• Fuera de Waix (Android y otras apps): %.1f GB" % max(0.0, _u - _w))
                elif _r == "swap" and mi.get("SwapTotal"):
                    _w = _stat_kb("VmSwap") / 1048576; _u = G("SwapTotal") - G("SwapFree")
                    _fl.append("• Waix (con Termux): %.1f GB" % _w)
                    _fl.append("• Fuera de Waix (Android y otras apps): %.1f GB" % max(0.0, _u - _w))
                elif _r == "disco":
                    _c2 = globals().get("_DU_CACHE"); _d2 = shutil.disk_usage(os.path.expanduser("~"))
                    if _c2 and _c2[1]:
                        _w = sum(x[1] for x in _c2[1]); _fl.append("• Waix: %.1f GB" % _w)
                        _fl.append("• Fuera de Waix (Android, fotos, videos y otras apps): %.1f GB" % max(0.0, _d2.used / 1073741824 - _w))
                elif _r == "bat":
                    _fl.append("• Android no deja ver desde Waix cuánta batería gasta cada app; solo el total de arriba.")
                if _fl:
                    _lin.append("Waix y fuera de Waix:")
                    _lin.extend(_fl)
                    if _r in ("cpu", "ram", "swap"): _lin.append("(Android no deja ver el nombre de cada app desde Waix; por eso «fuera de Waix» va en un solo total.)")
            except Exception: pass
            return self._json(200, {"r": _r, "lineas": _lin})
        if self.path.startswith("/api/recursos"):'''
s = s.replace(old, new)
compile(s, f, "exec")
shutil.copy(f, f + ".bak-fuera1116")
open(f, "w", encoding="utf-8").write(s)
print("ok")
