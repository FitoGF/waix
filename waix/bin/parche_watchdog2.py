#!/data/data/com.termux/files/usr/bin/python3
"""27/11 grok-bot: el vigilante se revisa siempre, no solo cuando Telegram está caído."""
import os, shutil
H = os.path.expanduser
PATH = H("~/waix/bin/watchdog.sh")
STAMP = "msj1127b"
def main():
    src = open(PATH, encoding="utf-8").read()
    i = src.find('    if ! kill -0 "$(cat $HOME/waix/work/vigilante_mensajes.pid')
    if i < 0:
        raise SystemExit("no hallé el bloque del vigilante")
    j = src.find("    fi\n", src.find("vigilante_mensajes.py iniciado", i)) + len("    fi\n")
    block = src[i:j]
    rest = src[:i] + src[j:]
    # cerrar el if de Telegram: el primer "\n    fi\n" después de "telegram.py iniciado"
    k = rest.find("telegram.py iniciado")
    f = rest.find("\n    fi\n", k)
    if f < 0:
        raise SystemExit("no hallé el cierre del if de Telegram")
    f += len("\n    fi\n")
    new = rest[:f] + "    # 27/11 grok-bot: vigilante de mensajes (WhatsApp/Telegram) siempre vivo\n" + block + rest[f:]
    if new == src:
        print("sin cambios"); return
    dst = PATH + ".bak-" + STAMP
    if not os.path.exists(dst):
        shutil.copy2(PATH, dst); print("bak", dst)
    tmp = PATH + ".tmp"
    open(tmp, "w", encoding="utf-8").write(new)
    os.chmod(tmp, 0o700); os.replace(tmp, PATH)  # inodo nuevo: el bash que corre no se corrompe
    print("ok watchdog.sh")
if __name__ == "__main__":
    main()
