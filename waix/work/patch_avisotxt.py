# -*- coding: utf-8 -*-
import os, shutil, sys

p = os.path.expanduser("~/waix/bin/waix-api.py")
bak = p + ".bak-avisotxt1125"
if not os.path.exists(bak):
    shutil.copy2(p, bak)
    print("bak ok", bak, os.path.getsize(bak))
else:
    print("bak already exists", bak)

src = open(p, encoding="utf-8").read()

old1 = '''def _avisar_consejo(texto, hora, para="ambos", adjuntos=None, idioma=""):  # 11/11 17:20: despierta a los mentores (rutina «Consejo en tiempo real»); el enlace lo pega el dueño
    def _env():
'''

new1 = '''def _avisar_consejo(texto, hora, para="ambos", adjuntos=None, idioma=""):  # 11/11 17:20: despierta a los mentores (rutina «Consejo en tiempo real»); el enlace lo pega el dueño
    # 25/11 (GROK): si el mensaje va solo con adjuntos, el aviso no llega vacío; incluye ruta en Drive además de la local
    adjuntos = list(adjuntos or [])
    texto = str(texto or "")
    if adjuntos:
        adj_aviso = []
        for r in adjuntos:
            s = str(r)
            adj_aviso.append(s)
            nom = os.path.basename(s.rstrip("/"))
            if nom and not s.startswith("gdrive:"):
                adj_aviso.append("gdrive:Waix/Consejo/adjuntos/" + nom)
        adjuntos = adj_aviso
        if not texto.strip() or texto.strip() == "(solo adjuntos)":
            n = sum(1 for r in adjuntos if not str(r).startswith("gdrive:"))
            texto = "(sin texto, solo adjuntos: %d)" % n
    def _env():
'''

old2 = '_avisar_consejo(t or "(solo adjuntos)", hora, para, rutas, idi)'
new2 = '_avisar_consejo(t, hora, para, rutas, idi)'

ok = True
if old1 not in src:
    print("ERROR: bloque _avisar_consejo no encontrado")
    ok = False
else:
    src = src.replace(old1, new1, 1)
    print("patched _avisar_consejo")
if old2 not in src:
    print("ERROR: llamada t or (solo adjuntos) no encontrada")
    ok = False
else:
    src = src.replace(old2, new2, 1)
    print("patched caller")
if not ok:
    sys.exit(1)
if src.count(new1) != 1 or src.count(new2) != 1:
    print("ERROR: conteo inesperado", src.count(new1), src.count(new2))
    sys.exit(1)
open(p, "w", encoding="utf-8").write(src)
print("written", p, "bytes", len(src.encode("utf-8")))
