#!/data/data/com.termux/files/usr/bin/python3
import os, shutil
H = os.path.expanduser
STAMP = "msj1127"
PATH = H("~/waix/www/index.html")
SCRIPT = '<script src="/mensajes_ui.js"></script>'
BTN = '<button class="btn-top" onclick="menuNavigate(function(){ location.href=\'/mensajes.html\'; });" style="width: 100%; text-align: left;">📩 Mensajes</button>'

def main():
    src = open(PATH, encoding="utf-8").read()
    changed = False
    dst = PATH + ".bak-" + STAMP
    if "mensajes_ui.js" in src and "mensajes.html" in src:
        print("index.html ya tenía el enlace de Mensajes")
        return
    if not os.path.exists(dst):
        shutil.copy2(PATH, dst)
        print("bak", dst)
    if "mensajes_ui.js" not in src:
        if "</body>" in src:
            src = src.replace("</body>", SCRIPT + "\n</body>", 1)
            changed = True
        else:
            src += "\n" + SCRIPT + "\n"
            changed = True
    if "mensajes.html" not in src:
        # intentar el menú superior
        keys = [
            "🧑‍🏫 Consejo de mentores",
            "openConsejo()",
            'id="topDropdownContent"',
        ]
        inserted = False
        for k in keys:
            i = src.find(k)
            if i < 0:
                continue
            # si es el texto del botón, insertar un botón justo después de ese botón
            if "Consejo de mentores" in k or "openConsejo()" in k:
                end = src.find("</button>", i)
                if end > 0:
                    src = src[:end+9] + "\n        " + BTN + src[end+9:]
                    inserted = True
                    changed = True
                    break
        if not inserted:
            # fallback: un enlace arriba del body
            src = src.replace("<body>", "<body>\n<a href=\"/mensajes.html\" style=\"position:fixed;top:8px;left:8px;z-index:8000;color:#e08a2c;text-decoration:none\">📩 Mensajes</a>\n", 1)
            changed = True
    if changed:
        open(PATH, "w", encoding="utf-8").write(src)
        print("ok index.html")
    else:
        print("index.html sin cambios")

if __name__ == "__main__":
    main()
