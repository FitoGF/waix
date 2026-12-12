# EJEMPLO RESUELTO (análogo, no es el paso 4 de backstage_completo): una ruta GET que MEZCLA dos fuentes
# (lista en memoria + archivo .jsonl de fondo, desde 'since') y las ORDENA por hora, todo DENTRO del bloque de la ruta.
import json, os, sys, tempfile, threading, time, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
NOTAS = [{"ts": 10.0, "msg": "a"}, {"ts": 30.0, "msg": "c"}]
EXTRA = os.path.join(tempfile.gettempdir(), "notas_extra.jsonl")   # en el proyecto real: el archivo de fondo
def notas_desde(since): return [n for n in NOTAS if n["ts"] > since]

class H(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith("/api/notas"):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            since = float((q.get("since") or ["0"])[0] or 0)
            items = notas_desde(since)                       # fuente 1
            try:                                             # fuente 2: puede no existir -> try
                for l in open(EXTRA, encoding="utf-8"):
                    r = json.loads(l)
                    if r.get("t", 0) > since: items.append({"ts": r["t"], "msg": r.get("texto", "")})  # mismo formato
            except Exception: pass
            items.sort(key=lambda r: r.get("ts", 0))         # orden por hora AQUÍ, cerca de la ruta
            return self._json(200, {"notas": items})
        return self._json(404, {"error": "no"})

if __name__ == "__main__":
    open(EXTRA, "w").write(json.dumps({"t": 20.0, "texto": "b"}) + "\n" + json.dumps({"t": 5.0, "texto": "viejo"}) + "\n")
    s = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
    r = json.load(urllib.request.urlopen(f"http://127.0.0.1:{s.server_port}/api/notas?since=6"))
    print([n["msg"] for n in r["notas"]]); s.shutdown()   # -> ['a', 'b', 'c']
