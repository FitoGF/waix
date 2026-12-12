import subprocess

COMANDOS_OK = frozenset({
    "getprop",
    "dumpsys battery",
    "settings get *",
    "pm list packages",
})

def _permitido(argv):
    parts = [str(x) for x in (argv or [])]
    if not parts:
        return False
    low = [p.lower() for p in parts]
    if any(t in low for t in ("reboot", "install", "uninstall", "put", "root", "remount")):
        return False
    if parts[0] == "getprop":
        return True
    if len(parts) >= 2 and parts[0] == "dumpsys" and parts[1] == "battery":
        return True
    if len(parts) >= 2 and parts[0] == "settings" and parts[1] == "get":
        return True
    if len(parts) >= 2 and parts[0] == "pm" and parts[1] == "list":
        return True
    return False

def correr(argv, run=None):
    argv = list(argv or [])
    if not _permitido(argv):
        return "DENEGADO"
    r = (subprocess.run(argv, capture_output=True, text=True) if run is None else run(argv))
    return getattr(r, "stdout", "") or ""
