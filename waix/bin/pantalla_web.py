#!/usr/bin/env python3
"""Waix · puerta fija de la «pantalla para captcha» (09/12). Escucha siempre en 127.0.0.1:6087.
- Mientras hay una espera activa (work/chat_web_estado.json: activo y no vencido) y Xvnc responde:
  o la pantalla del usuario está encendida (work/pantalla_usuario.json) y Xvnc responde:
  se comporta como websockify + noVNC (página vnc.html y websocket hacia Xvnc 127.0.0.1:5907).
- Si no: muestra una página sencilla «Ya no hace falta» (HTTP 200), nunca «conexión rechazada»."""
import json, os, socket, sys, time
from websockify.websocketproxy import ProxyRequestHandler, WebSocketProxy

HOME = os.path.expanduser("~")
WORK = f"{HOME}/waix/work"
ESTADO = f"{WORK}/chat_web_estado.json"
NOVNC = f"{HOME}/waix/opt/noVNC"
PUERTO, VNCPORT = 6087, 5907

def estado():
    try: return json.load(open(ESTADO))
    except Exception: return {}

def vivo(puerto):
    try:
        s = socket.create_connection(("127.0.0.1", puerto), 1.5); s.close(); return True
    except Exception: return False

USUARIO = f"{WORK}/pantalla_usuario.json"   # botón «🖥️ Pantalla»: {"encendida": bool}
USO = f"{WORK}/pantalla_uso.json"           # {"clientes": n, "ultimo": ts}
INACTIVO = 15 * 60

def usuario_encendida():
    try: return bool(json.load(open(USUARIO)).get("encendida"))
    except Exception: return False

def captcha_activo():
    e = estado()
    return bool(e.get("activo")) and time.time() < float(e.get("vence", 0)) + 20

def activo():
    """La puerta deja conectar si hay una espera de captcha vigente O si la pantalla del usuario
    está encendida (botón «🖥️ Pantalla»), y Xvnc :7 responde."""
    return (captcha_activo() or usuario_encendida()) and vivo(VNCPORT)

CLIENTES = [0]
def _uso(delta_clientes=0):
    CLIENTES[0] = max(0, CLIENTES[0] + delta_clientes)
    try:
        json.dump({"clientes": CLIENTES[0], "ultimo": int(time.time())}, open(USO, "w"))
    except Exception: pass

def _vigilante():
    """Apaga la pantalla del usuario tras 15 min sin ningún visor conectado.
    Nunca toca una sesión de colmena_web en curso."""
    import threading
    def loop():
        sys.path.insert(0, f"{HOME}/waix/bin")
        import pantalla_control as PC
        while True:
            time.sleep(30)
            try:
                if not PC.usuario_encendida() or CLIENTES[0] > 0: continue
                u = json.load(open(USO)) if os.path.exists(USO) else {}
                ult = float(u.get("ultimo") or PC.leer(USUARIO).get("desde") or time.time())
                if time.time() - ult > INACTIVO and not PC.colmena_activa():
                    PC.apagar()
            except Exception: pass
    threading.Thread(target=loop, daemon=True).start()

def pagina():
    e = estado()
    if e.get("activo") and time.time() >= float(e.get("vence", 0)):
        det = "Se acabó el tiempo de espera."
    elif e.get("resuelto"):
        det = "Gracias, ya quedó resuelto."
    else:
        det = "Por ahora Waix no necesita ayuda."
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Waix</title>
<style>body{{font-family:sans-serif;background:#0b1220;color:#e2e8f0;display:flex;align-items:center;
justify-content:center;height:100vh;margin:0;text-align:center}}div{{padding:24px}}h1{{font-size:26px}}</style></head>
<body><div><h1>✅ Ya no hace falta</h1><p>{det}</p><p>Puede cerrar esta página.</p></div></body></html>""".encode()

class Handler(ProxyRequestHandler):
    def new_websocket_client(self):
        _uso(+1)
        try: return super().new_websocket_client()
        finally: _uso(-1)

    def _responder_pagina(self):
        b = pagina()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD": self.wfile.write(b)

    def do_HEAD(self):
        if not activo() or self.path in ("/", "/index.html"): return self._responder_pagina()
        return super().do_GET()

    def do_GET(self):
        up = (self.headers.get("Upgrade", "") or "").lower() == "websocket"
        if not activo():
            if up:
                self.send_error(410, "Ya no hace falta"); return
            return self._responder_pagina()
        if self.path in ("/", "/index.html") and not up:
            self.send_response(302)
            self.send_header("Location", "/vnc.html?autoconnect=1&resize=scale&reconnect=1")
            self.send_header("Content-Length", "0")
            self.end_headers(); return
        return super().do_GET()

if __name__ == "__main__":
    _uso(0)
    _vigilante()
    srv = WebSocketProxy(Handler, listen_host="127.0.0.1", listen_port=PUERTO, web=NOVNC,
                         target_host="127.0.0.1", target_port=VNCPORT,
                           daemon=False, verbose=False)
    srv.start_server()
