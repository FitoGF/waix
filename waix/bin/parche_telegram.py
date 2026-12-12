#!/data/data/com.termux/files/usr/bin/python3
"""Gancho en telegram.py: registra mensajes de invitados sin segundo getUpdates."""
import os, shutil, sys
H = os.path.expanduser
STAMP = "msj1127"
PATH = H("~/waix/bin/telegram.py")
MARKER = "agente_mensajes"

HOOK = '''
    try:
        import agente_mensajes as _am
        _tipo = "texto"
        if m.get("sticker"):
            _tipo = "sticker"
        else:
            _med = media_of(m)
            if _med:
                _mime = (_med[2] or "")
                _tipo = {"image": "imagen", "audio": "audio", "video": "video"}.get(_mime.split("/")[0], "archivo")
        _txt = text or (("[%s]" % _tipo) if _tipo != "texto" else "")
        if _txt or _tipo != "texto":
            _r = _am.registrar_telegram(uid, (nombre or "").strip() or str(uid), _txt, _tipo, ts=m.get("date"), raw_id=m.get("message_id") or "")
            if _r and _r.get("detener_auto"):
                return
    except Exception as e:
        log("agenda: " + type(e).__name__)
'''

ADMIN = '''
    # 27/11 FitoGF: agenda y aprobación de respuestas (agente PLUTVS)
    cmd0 = p[0].split("@")[0]
    if cmd0 in ("/agenda", "/bandeja", "/cliente", "/familiar", "/amigo", "/spam", "/desconocido", "/aprobar", "/descartar"):
        try:
            import agente_mensajes as _am
            if cmd0 == "/agenda":
                lines = []
                for x in _am.listar_agenda():
                    lines.append("%s — %s (wa %s / tg %s)" % (x.get("nombre"), x.get("categoria"), ",".join(x.get("whatsapp") or []) or "—", ",".join(x.get("telegram") or []) or "—"))
                send_text(c, "Agenda:\\n" + ("\\n".join(lines) or "vacía"), cid); return True
            if cmd0 == "/bandeja":
                lines = []
                for it in _am.listar_bandeja(estado="pendiente"):
                    lines.append("%s [%s] %s (%s): %s" % (it.get("id"), it.get("canal"), it.get("nombre"), it.get("categoria"), (it.get("texto") or "")[:80]))
                send_text(c, "Pendientes:\\n" + ("\\n".join(lines) or "ninguno"), cid); return True
            if cmd0 in ("/cliente", "/familiar", "/amigo", "/spam", "/desconocido"):
                if len(p) < 2:
                    send_text(c, "Uso: %s <número o id>" % cmd0, cid); return True
                cat = cmd0[1:]
                ident = p[1]
                nombre = " ".join(p[2:]).strip() or None
                kw = {}
                if ident.startswith("c-") or ident.startswith("m-"):
                    if ident.startswith("m-"):
                        it = _am.item_por_id(ident)
                        kw["cid"] = (it or {}).get("contacto_id")
                    else:
                        kw["cid"] = ident
                elif len(__import__("re").sub(r"\\D", "", ident)) >= 10:
                    kw["whatsapp"] = ident
                else:
                    kw["telegram"] = ident
                r = _am.clasificar(cat, nombre=nombre, **kw)
                send_text(c, ("Clasificado como %s: %s" % (cat, (r.get("contacto") or {}).get("nombre"))) if r.get("ok") else (r.get("error") or "error"), cid)
                return True
            if cmd0 in ("/aprobar", "/descartar"):
                if len(p) < 2:
                    send_text(c, "Uso: %s <id>" % cmd0, cid); return True
                r = _am.aprobar(p[1], confirmar=True) if cmd0 == "/aprobar" else _am.descartar(p[1])
                send_text(c, "Hecho." if r.get("ok") else (r.get("error") or "error"), cid)
                return True
        except Exception as e:
            send_text(c, "No pude completar el comando.", cid); log("agenda cmd: " + type(e).__name__); return True
'''

def bak(path):
    dst = path + ".bak-" + STAMP
    if not os.path.exists(dst):
        shutil.copy2(path, dst)
        print("bak", dst)
    else:
        print("bak existe", dst)

def main():
    if not os.path.isfile(PATH):
        raise SystemExit("no está telegram.py")
    src = open(PATH, encoding="utf-8").read()
    if "registrar_telegram" in src and "detener_auto" in src:
        print("telegram.py ya tenía el gancho")
        return
    bak(PATH)
    if "def handle_guest(" not in src or "nombre = " not in src:
        raise SystemExit("telegram.py no tiene la forma esperada de handle_guest")
    # insertar el gancho tras asignar nombre en handle_guest
    needle = None
    for line in src.splitlines(True):
        if "def handle_guest(" in line:
            pass
    # más preciso: primera asignación de nombre = dentro de handle_guest
    i = src.find("def handle_guest(")
    j = src.find("def handle(", i + 1)
    block = src[i:j]
    # buscar la línea de nombre =
    import re
    m = re.search(r"\n    nombre = .+\n", block)
    if not m:
        raise SystemExit("no hallé 'nombre =' en handle_guest")
    block2 = block[:m.end()] + HOOK + block[m.end():]
    src = src[:i] + block2 + src[j:]
    if "return False" not in src[src.find("def admin_cmd("):src.find("def media_of(") if "def media_of(" in src else src.find("def handle_guest(")]:
        # still try
        pass
    # insertar comandos admin antes del return False de admin_cmd
    idx = src.find("def admin_cmd(")
    ret = src.find("    return False\n", idx)
    if ret < 0:
        raise SystemExit("no hallé el return False de admin_cmd")
    src = src[:ret] + ADMIN + src[ret:]
    open(PATH, "w", encoding="utf-8").write(src)
    print("ok telegram.py")

if __name__ == "__main__":
    main()
