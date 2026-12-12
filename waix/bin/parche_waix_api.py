#!/data/data/com.termux/files/usr/bin/python3
import os, shutil, sys
H = os.path.expanduser
STAMP = "msj1127"
PATH = H("~/waix/bin/waix-api.py")

GET = '''        if self.path.startswith("/api/mensajes") or self.path.startswith("/api/agenda"):
            try:
                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                import agente_mensajes as _am
                return self._json(200, _am.api_get(self.path))
            except Exception as e:
                return self._json(500, {"ok": False, "error": str(e)[:160]})
'''

POST = '''        if self.path.startswith("/api/mensajes") or self.path.startswith("/api/agenda"):
            try:
                _n = int(self.headers.get("Content-Length") or 0)
                _raw = self.rfile.read(_n) if _n else b"{}"
                _d = json.loads(_raw.decode("utf-8", "replace") or "{}")
                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                import agente_mensajes as _am
                return self._json(200, _am.api_post(self.path, _d if isinstance(_d, dict) else {}))
            except Exception as e:
                return self._json(500, {"ok": False, "error": str(e)[:160]})
'''

def bak(path):
    dst = path + ".bak-" + STAMP
    if not os.path.exists(dst):
        shutil.copy2(path, dst)
        print("bak", dst)
    else:
        print("bak existe", dst)

def main():
    src = open(PATH, encoding="utf-8").read()
    if 'self.path.startswith("/api/mensajes")' in src:
        print("waix-api.py ya tenía /api/mensajes")
        return
    bak(PATH)
    # GET: justo después del bloque /api/notify, antes de /api/ntfy/status si existe
    anchors = [
        '        if self.path.startswith("/api/ntfy/status"):',
        '        if self.path.startswith("/api/telegram/status"):',
        '        if self.path.startswith("/api/escuchar"):',
    ]
    placed = False
    for a in anchors:
        if a in src:
            src = src.replace(a, GET + a, 1)
            placed = True
            break
    if not placed:
        raise SystemExit("no hallé ancla GET en waix-api.py")
    # POST: al inicio de do_POST, tras la definición
    i = src.find("    def do_POST(self):")
    if i < 0:
        raise SystemExit("no hallé do_POST")
    nl = src.find("\n", i)
    # insertar en la siguiente línea indentada del método
    src = src[:nl+1] + POST + src[nl+1:]
    open(PATH, "w", encoding="utf-8").write(src)
    print("ok waix-api.py")

if __name__ == "__main__":
    main()
