"""Waix · control de la «Pantalla de Waix» (09/12, botón «🖥️ Pantalla» de FitoGF).
Enciende bajo demanda Xvnc :7 (5907) + un escritorio ligero (SDL2, sin Chromium),
y deja la puerta pantalla_web.py (6087) siempre disponible.
Estado compartido: work/pantalla_usuario.json  {"encendida": bool, "desde": ts}
No apaga Xvnc si hay una sesión de colmena_web (chat web / captcha) en curso."""
import json, os, signal, socket, subprocess, time
HOME = os.path.expanduser("~")
PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
WORK = f"{HOME}/waix/work"
BIN = f"{HOME}/waix/bin"
USUARIO = f"{WORK}/pantalla_usuario.json"
ESTADO_CHAT = f"{WORK}/chat_web_estado.json"
URL = "http://127.0.0.1:6087/vnc.html?autoconnect=1&resize=scale&reconnect=1"
VNCPORT, PUERTA = 5907, 6087

def vivo(puerto):
    try:
        s = socket.create_connection(("127.0.0.1", puerto), 1.0); s.close(); return True
    except Exception: return False

def leer(path):
    try: return json.load(open(path))
    except Exception: return {}

def escribir(path, d):
    tmp = path + ".tmp"
    json.dump(d, open(tmp, "w")); os.replace(tmp, path)

def pids_con(fragmento, estricto=True):
    """PIDs cuyo programa (argv[0] o argv[1], p. ej. python <script>) termina en `fragmento`.
    estricto evita confundir un `bash -c '... fragmento ...'` con el proceso real."""
    out = []
    for d in os.listdir("/proc"):
        if not d.isdigit() or int(d) == os.getpid(): continue
        try: args = [a.decode(errors="ignore") for a in open(f"/proc/{d}/cmdline", "rb").read().split(b"\0") if a]
        except Exception: continue
        if not args: continue
        if os.path.basename(args[0]) in ("bash", "sh", "dash", "zsh", "ssh", "sshd", "timeout", "taskset"): continue
        cand = args
        if any(a.endswith(fragmento) for a in cand): out.append(int(d))
    return out

def colmena_activa():
    """Hay una sesión de chat web (colmena_web) o una espera de captcha vigente."""
    if pids_con("/bin/colmena_web.py"): return True
    e = leer(ESTADO_CHAT)
    return bool(e.get("activo")) and time.time() < float(e.get("vence", 0)) + 20

def usuario_encendida():
    return bool(leer(USUARIO).get("encendida"))

def _lanzar(args, log):
    return subprocess.Popen(["taskset", "-c", "0-6"] + args, stdout=open(log, "a"), stderr=subprocess.STDOUT,
                            stdin=subprocess.DEVNULL, start_new_session=True)

def asegurar_xvnc():
    """Arranca Xvnc :7 si no responde en 5907. Devuelve True si responde."""
    if vivo(VNCPORT): return True
    for f in ("/tmp/.X7-lock", f"{PREFIX}/tmp/.X7-lock"):
        if os.path.exists(f):
            try:
                pid = int(open(f).read().strip()); os.kill(pid, 0)
            except ProcessLookupError: os.remove(f)
            except Exception: pass
    _lanzar(["Xvnc", ":7", "-geometry", "720x1280", "-depth", "24", "-SecurityTypes", "None", "-localhost",
             "-rfbport", str(VNCPORT), "-AlwaysShared", "-BlacklistThreshold", "1000"], f"{WORK}/chat_web_xvnc.log")
    for _ in range(20):
        time.sleep(0.5)
        if vivo(VNCPORT): return True
    return False

def asegurar_puerta():
    if vivo(PUERTA): return True
    _lanzar(["python", f"{BIN}/pantalla_web.py"], f"{WORK}/pantalla_web.log")
    for _ in range(20):
        time.sleep(0.5)
        if vivo(PUERTA): return True
    return False

def asegurar_escritorio():
    if pids_con("/bin/pantalla_escritorio.py"): return True
    _lanzar(["python", f"{BIN}/pantalla_escritorio.py"], f"{WORK}/pantalla_escritorio.log")
    return True

def encender():
    xv = asegurar_xvnc()
    puerta = asegurar_puerta()
    if xv: asegurar_escritorio()
    e = leer(USUARIO)
    if not e.get("encendida"):
        e["desde"] = int(time.time())
        escribir(f"{WORK}/pantalla_uso.json", {"clientes": 0, "ultimo": int(time.time())})
    e["encendida"] = True
    escribir(USUARIO, e)
    return {"ok": xv and puerta, "encendida": True, "xvnc": xv, "puerta": puerta, "url": URL}

def apagar(forzar=False):
    e = leer(USUARIO); e["encendida"] = False; e["apagada"] = int(time.time()); escribir(USUARIO, e)
    if colmena_activa() and not forzar:
        return {"ok": True, "encendida": False, "nota": "hay una sesión de chat web en curso: no se apaga la pantalla virtual"}
    for p in pids_con("/bin/pantalla_escritorio.py"):
        try: os.kill(p, signal.SIGTERM)
        except Exception: pass
    time.sleep(1)
    for p in pids_con("Xvnc"):
        try:
            if ":7" not in open(f"/proc/{p}/cmdline", "rb").read().decode(errors="ignore"): continue
        except Exception: continue
        try: os.kill(p, signal.SIGTERM)
        except Exception: pass
    return {"ok": True, "encendida": False}

def estado():
    return {"ok": True, "encendida": usuario_encendida(), "xvnc": vivo(VNCPORT), "puerta": vivo(PUERTA),
            "escritorio": bool(pids_con("/bin/pantalla_escritorio.py")), "colmena": colmena_activa(), "url": URL}

if __name__ == "__main__":
    import sys
    a = sys.argv[1] if len(sys.argv) > 1 else "estado"
    print(json.dumps({"on": encender, "off": apagar}.get(a, estado)(), ensure_ascii=False))
