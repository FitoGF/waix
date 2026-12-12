#!/data/data/com.termux/files/usr/bin/python3
import os, shutil
H = os.path.expanduser
STAMP = "msj1127"
CANDIDATES = [H("~/waix/bin/watchdog.sh"), H("~/waix/watchdog.sh")]

BLOCK = '''
    if ! kill -0 "$(cat $HOME/waix/work/vigilante_mensajes.pid 2>/dev/null)" 2>/dev/null; then
        setsid nohup python "$HOME/waix/bin/vigilante_mensajes.py" >> "$HOME/waix/work/vigilante_mensajes.log" 2>&1 < /dev/null &
        echo $! > "$HOME/waix/work/vigilante_mensajes.pid"
        echo "[$(date)] vigilante_mensajes.py iniciado" >> ~/waix/work/watchdog.log
    fi
'''

def main():
    path = next((p for p in CANDIDATES if os.path.isfile(p)), None)
    if not path:
        raise SystemExit("no hallé watchdog.sh")
    src = open(path, encoding="utf-8").read()
    if "vigilante_mensajes.py" in src:
        print("watchdog ya arranca el vigilante")
        return
    dst = path + ".bak-" + STAMP
    if not os.path.exists(dst):
        shutil.copy2(path, dst)
        print("bak", dst)
    needle = 'echo "[$(date)] telegram.py iniciado" >> ~/waix/work/watchdog.log'
    if needle not in src:
        # probar variante sin $HOME
        needle = 'telegram.py iniciado'
        idx = src.find(needle)
        if idx < 0:
            raise SystemExit("no hallé el arranque de telegram.py en watchdog")
        # insertar después de esa línea
        end = src.find("\n", idx)
        src = src[:end+1] + BLOCK + src[end+1:]
    else:
        src = src.replace(needle, needle + "\n" + BLOCK, 1)
    open(path, "w", encoding="utf-8").write(src)
    print("ok", path)

if __name__ == "__main__":
    main()
