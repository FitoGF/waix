#!/data/data/com.termux/files/usr/bin/python3
"""27/11 grok-bot: agenda/bandeja solo desde el propio teléfono o Tailscale, y comandos de agenda en el chat."""
import os, shutil
H = os.path.expanduser
PATH = H("~/waix/bin/waix-api.py")
STAMP = "msj1127b"
GUARD = '''            if not (self.client_address[0] in ("127.0.0.1", "::1", "::ffff:127.0.0.1") or self.client_address[0].startswith("100.")):
                return self._json(403, {"ok": False, "error": "solo desde el teléfono"})  # 27/11 grok-bot: agenda privada
'''
CHAT = '''            try:  # 27/11 FitoGF: agenda y bandeja desde el chat (agente PLUTVS)
                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                import agente_mensajes as _am
                _rc = _am.comando_chat(text)
                if _rc:
                    return self._json(200, {"reply": _rc, "tools": ["agenda_mensajes"]})
            except Exception:
                pass
'''
def main():
    src = open(PATH, encoding="utf-8").read()
    if "agenda privada" in src and "comando_chat" in src:
        print("ya estaba"); return
    dst = PATH + ".bak-" + STAMP
    if not os.path.exists(dst):
        shutil.copy2(PATH, dst); print("bak", dst)
    a = '        if self.path.startswith("/api/mensajes") or self.path.startswith("/api/agenda"):\n'
    n = src.count(a)
    if n != 2:
        raise SystemExit("esperaba 2 bloques /api/mensajes, hay %d" % n)
    src = src.replace(a, a + GUARD)
    i = src.find('        if self.path.startswith("/api/chat") or self.path.startswith("/api/agent"):')
    j = src.find('            force = body.get("mode")', i)
    if i < 0 or j < 0:
        raise SystemExit("no hallé el chat")
    src = src[:j] + CHAT + src[j:]
    tmp = PATH + ".tmp"
    open(tmp, "w", encoding="utf-8").write(src)
    os.chmod(tmp, 0o600); os.replace(tmp, PATH)
    print("ok waix-api.py")
if __name__ == "__main__":
    main()
