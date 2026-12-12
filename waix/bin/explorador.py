# -*- coding: utf-8 -*-
"""07/12/2026 GROK: Explorador de archivos de Waix (pedido de FitoGF 06:59).
Acceso amplio: carpeta de Termux y memoria del teléfono (lectura y escritura), resto del sistema en solo lectura.
Sin root. Archivos secretos ocultos. Borrar = mover a ~/waix/papelera (con confirmación)."""
import os, re, time, shutil, mimetypes, fnmatch

HOME = os.path.realpath(os.path.expanduser("~"))
SDCARD = "/storage/emulated/0"
PAPELERA = os.path.join(HOME, "waix", "papelera")
RAICES = [{"nombre": "Waix (Termux)", "ruta": HOME}, {"nombre": "Memoria del teléfono", "ruta": SDCARD},
          {"nombre": "Sistema (solo lectura)", "ruta": "/"}]
ESCRIBIBLES = [HOME, SDCARD]
SECRETOS_RUTAS = [os.path.join(HOME, p) for p in (".bashrc", ".ssh", ".waix/vault", ".config/rclone", ".netrc", ".gnupg", ".env")]
SECRETOS_NOMBRES = ["*enlace*.txt", "*.pem", "id_rsa*", "id_ed25519*", ".env", "*token*.txt", "*clave*.txt"]

def _real(r):
    r = (r or HOME).strip() or HOME
    if r.startswith("~"): r = os.path.expanduser(r)
    return os.path.realpath(r)

def secreto(p):
    for s in SECRETOS_RUTAS:
        if p == s or p.startswith(s + os.sep): return True
    b = os.path.basename(p).lower()
    return any(fnmatch.fnmatch(b, pat) for pat in SECRETOS_NOMBRES)

def escribible(p):
    if secreto(p): return False
    return any(p == e or p.startswith(e + os.sep) for e in ESCRIBIBLES)

def _chk(p, escribir=False):
    if secreto(p): raise ValueError("archivo protegido (secreto)")
    if escribir and not escribible(p): raise ValueError("esta zona es de solo lectura")
    return p


# 07/12 GROK: tamaño y cantidad de archivos de cada carpeta sin abrirla (FitoGF 13:58)
_CACHE_C = {}
def _info_carpeta(f, limite, tope=20000, paso=0.25):
    """c = elementos directos (-1 sin acceso), t = tamaño total, na = elementos sin acceso, aprox = conteo cortado por tiempo."""
    k = _CACHE_C.get(f)
    if k and time.time() - k[0] < 600: return k[1]
    if time.time() > limite[0] + 2:
        _encolar(f); return {"aprox": True}
    try: dentro = os.listdir(f)
    except Exception: return {"c": -1, "sin_acceso": 1}
    if not dentro:
        r = {"c": 0, "t": 0, "na": 0, "aprox": False}; _CACHE_C[f] = (time.time(), r); return r
    if time.time() > limite[0]:
        _encolar(f); return {"c": len(dentro), "aprox": True}
    tot, na, vistos, aprox = 0, 0, 0, False
    pila = [f]; fin = min(limite[0], time.time() + paso)
    while pila:
        if time.time() > fin or vistos > tope: aprox = True; break
        q = pila.pop()
        try: it = os.scandir(q)
        except Exception: na += 1; continue
        with it:
            for e in it:
                vistos += 1
                try:
                    if e.is_dir(follow_symlinks=False): pila.append(e.path)
                    elif e.is_file(follow_symlinks=False): tot += e.stat(follow_symlinks=False).st_size
                except Exception: na += 1
    r = {"c": len(dentro), "t": tot, "na": na, "aprox": aprox}
    if not aprox: _CACHE_C[f] = (time.time(), r)
    else: _encolar(f)
    return r

import threading
_COLA, _EN_COLA = [], set(); _EV = threading.Event()
def _encolar(f):
    if f in _EN_COLA: return
    _EN_COLA.add(f); _COLA.append(f); _EV.set()
    if not _HILO[0]:
        _HILO[0] = threading.Thread(target=_trabajar, daemon=True); _HILO[0].start()
_HILO = [None]
def _trabajar():
    """Calcula en segundo plano el tamaño completo de las carpetas grandes (queda en caché 10 min)."""
    while True:
        _EV.wait(60); _EV.clear()
        while _COLA:
            f = _COLA.pop(0)
            try:
                r = _info_carpeta(f, [time.time() + 120], tope=300000, paso=110)
                if r.get("aprox") is False: pass
            except Exception: pass
            _EN_COLA.discard(f)

_PARCIAL = [None]
def acceso_parcial():
    """True si Android le oculta a Termux fotos/videos de otras apps (sin permiso de todos los archivos)."""
    if _PARCIAL[0] is None:
        try:
            cam = os.path.join(SDCARD, "DCIM", "Camera")
            _PARCIAL[0] = os.path.isdir(cam) and not any(os.path.isfile(os.path.join(cam, n)) for n in os.listdir(cam))
        except Exception: _PARCIAL[0] = False
    return _PARCIAL[0]

def listar(ruta):
    p = _chk(_real(ruta))
    if not os.path.isdir(p): raise ValueError("no es una carpeta")
    out = []; limite = [time.time() + 2.5]
    try: nombres = os.listdir(p)
    except PermissionError: return {"ok": True, "ruta": p, "items": [], "aviso": "Android no deja ver esta carpeta", "escribible": False, "raices": RAICES}
    for n in nombres:
        f = os.path.join(p, n)
        if secreto(os.path.realpath(f)) or secreto(f): continue
        try:
            st = os.stat(f); d = os.path.isdir(f)
            it = {"n": n, "d": d, "t": 0 if d else st.st_size, "m": int(st.st_mtime)}
            if d: it.update(_info_carpeta(f, limite))
            out.append(it)
        except Exception:
            out.append({"n": n, "d": False, "t": 0, "m": 0, "err": 1})
    out.sort(key=lambda x: (not x["d"], x["n"].lower()))
    r = {"ok": True, "ruta": p, "padre": os.path.dirname(p) if p != "/" else None, "items": out[:3000],
            "escribible": escribible(p), "raices": RAICES}
    if (p == SDCARD or p.startswith(SDCARD + os.sep)) and acceso_parcial():
        r["parcial"] = True
        r["aviso"] = "Android le oculta a Waix las fotos, videos y archivos de otras apps: algunas carpetas pueden verse vacías aunque no lo estén."
    return r

def leer(ruta, maximo=300000):
    p = _chk(_real(ruta))
    if not os.path.isfile(p): raise ValueError("no es un archivo")
    with open(p, "rb") as fh: b = fh.read(maximo + 1)
    if b"\x00" in b[:4000]: return {"ok": True, "ruta": p, "binario": True, "descripcion": describir(p)}
    return {"ok": True, "ruta": p, "texto": b[:maximo].decode("utf-8", "replace"), "cortado": len(b) > maximo, "escribible": escribible(p)}


# 07/12 GROK: describir archivos que no se pueden mostrar (FitoGF 10:53)
TIPOS = {"apk": "Instalador de una app de Android", "xapk": "Instalador de app de Android (paquete)", "apks": "Instalador de app de Android (paquete)",
 "zip": "Archivo comprimido ZIP", "jar": "Programa Java (comprimido)", "tar": "Archivo empaquetado TAR", "gz": "Archivo comprimido GZ", "tgz": "Archivo comprimido TAR.GZ",
 "xz": "Archivo comprimido XZ", "bz2": "Archivo comprimido BZ2", "7z": "Archivo comprimido 7-Zip", "rar": "Archivo comprimido RAR",
 "pdf": "Documento PDF", "doc": "Documento de Word", "docx": "Documento de Word", "xls": "Hoja de cálculo de Excel", "xlsx": "Hoja de cálculo de Excel",
 "ppt": "Presentación de PowerPoint", "pptx": "Presentación de PowerPoint", "odt": "Documento de texto (LibreOffice)",
 "gguf": "Modelo de inteligencia artificial (para el modelo local)", "bin": "Datos binarios (a veces pesos de un modelo de IA)", "safetensors": "Pesos de un modelo de IA",
 "pt": "Modelo de IA (PyTorch)", "onnx": "Modelo de IA (ONNX)", "tflite": "Modelo de IA para teléfono (TensorFlow Lite)",
 "db": "Base de datos", "sqlite": "Base de datos SQLite", "sqlite3": "Base de datos SQLite", "so": "Biblioteca de programa (Linux/Android)",
 "pyc": "Programa Python compilado", "dex": "Código de app Android", "ttf": "Tipo de letra (fuente)", "otf": "Tipo de letra (fuente)", "woff": "Tipo de letra web", "woff2": "Tipo de letra web",
 "heic": "Foto en formato HEIC", "tiff": "Imagen TIFF", "ico": "Ícono", "psd": "Imagen de Photoshop", "aac": "Audio AAC", "amr": "Grabación de voz AMR", "wma": "Audio WMA",
 "avi": "Video AVI", "wmv": "Video WMV", "flv": "Video FLV", "iso": "Imagen de disco", "img": "Imagen de disco", "exe": "Programa de Windows", "deb": "Paquete de programa (Termux/Linux)",
 "torrent": "Archivo de descarga torrent", "vcf": "Contactos", "ics": "Evento de calendario", "epub": "Libro electrónico", "mobi": "Libro electrónico"}

def _tam(n):
    for u in ("bytes", "KB", "MB", "GB"):
        if n < 1024 or u == "GB": return ("%d %s" % (n, u)) if u == "bytes" else ("%.1f %s" % (n, u))
        n /= 1024.0

def describir(p):
    import subprocess, zipfile, tarfile
    n = os.path.basename(p); e = n.rsplit(".", 1)[-1].lower() if "." in n else ""
    st = os.stat(p); out = {"nombre": n, "tipo": TIPOS.get(e) or "", "tamano": _tam(st.st_size),
                            "fecha": time.strftime("%d/%m/%Y %H:%M", time.localtime(st.st_mtime)), "detalles": [], "consejo": ""}
    try:
        if e == "apk":
            r = subprocess.run(["aapt", "dump", "badging", p], capture_output=True, text=True, timeout=20).stdout
            m = re.search(r"application-label:'([^']*)'", r); k = re.search(r"package: name='([^']*)'.*?versionName='([^']*)'", r)
            if m: out["detalles"].append("App: " + m.group(1))
            if k: out["detalles"].append("Versión: " + k.group(2)); out["detalles"].append("Paquete: " + k.group(1))
            s2 = re.search(r"sdkVersion:'(\d+)'", r)
            if s2: out["detalles"].append("Necesita Android con API %s o más" % s2.group(1))
            out["consejo"] = "Para instalarla, toque «Descargar / abrir con otra app» y luego Instalar."
        elif e in ("zip", "jar", "xapk", "apks", "docx", "xlsx", "pptx", "epub", "odt") and zipfile.is_zipfile(p):
            with zipfile.ZipFile(p) as z:
                nl = z.namelist(); out["detalles"].append("Contiene %d archivos" % len(nl))
                if e in ("zip", "xapk", "apks"): out["detalles"] += ["• " + x for x in nl[:12]] + (["• …"] if len(nl) > 12 else [])
        elif e in ("tar", "gz", "tgz", "xz", "bz2") and tarfile.is_tarfile(p):
            with tarfile.open(p) as t:
                nl = []
                for i, m2 in enumerate(t):
                    if i >= 13: break
                    nl.append(m2.name)
            out["detalles"] += ["• " + x for x in nl[:12]] + (["• …"] if len(nl) > 12 else [])
        elif e == "pdf":
            try:
                r = subprocess.run(["pdfinfo", p], capture_output=True, text=True, timeout=15).stdout
                for l in r.splitlines():
                    if l.split(":")[0] in ("Title", "Pages", "Author"):
                        a, b = l.split(":", 1); b = b.strip()
                        if b: out["detalles"].append({"Title": "Título", "Pages": "Páginas", "Author": "Autor"}[a] + ": " + b)
            except Exception: pass
            out["consejo"] = "Para leerlo, toque «Descargar / abrir con otra app»."
        elif e == "gguf":
            out["consejo"] = "No se abre: lo usa el modelo local de Waix. No lo mueva ni lo borre si está en uso."
    except Exception as ex:
        out["detalles"].append("(no pude mirar adentro: %s)" % str(ex)[:80])
    if not out["tipo"]:
        try:
            f = subprocess.run(["file", "-b", p], capture_output=True, text=True, timeout=10).stdout.strip()
            out["tipo"] = "Archivo binario" + (" (" + f[:120] + ")" if f and f != "data" else ", tipo desconocido")
        except Exception:
            out["tipo"] = "Archivo binario, tipo desconocido"
    if not out["consejo"]: out["consejo"] = "No se puede mostrar aquí. Puede usar «Descargar / abrir con otra app»."
    return out

def api_get(path, q):
    r = (q.get("ruta") or [""])[0]
    if path.endswith("/listar"): return listar(r)
    if path.endswith("/leer"): return leer(r)
    return {"ok": False, "error": "acción desconocida"}

def archivo_para_bajar(ruta):
    p = _chk(_real(ruta))
    if not os.path.isfile(p): raise ValueError("no es un archivo")
    return p, (mimetypes.guess_type(p)[0] or "application/octet-stream")

def _nombre_ok(n):
    n = (n or "").strip()
    if not n or "/" in n or n in (".", ".."): raise ValueError("nombre no válido")
    return n

def _a_papelera(p):
    os.makedirs(PAPELERA, exist_ok=True)
    dst = os.path.join(PAPELERA, "explorador-%s-%s" % (time.strftime("%Y%m%d%H%M%S"), os.path.basename(p)))
    shutil.move(p, dst); return dst

def api_post(path, d):
    accion = path.rstrip("/").split("/")[-1]
    if accion == "carpeta":
        base = _chk(_real(d.get("ruta")), True); n = _nombre_ok(d.get("nombre"))
        os.makedirs(os.path.join(base, n)); return {"ok": True}
    if accion == "renombrar":
        p = _chk(_real(d.get("ruta")), True); n = _nombre_ok(d.get("nuevo"))
        dst = _chk(os.path.join(os.path.dirname(p), n), True)
        if os.path.exists(dst): raise ValueError("ya existe ese nombre")
        os.rename(p, dst); return {"ok": True, "ruta": dst}
    if accion in ("copiar", "mover"):
        p = _chk(_real(d.get("ruta")), accion == "mover"); dest = _chk(_real(d.get("destino")), True)
        if not os.path.isdir(dest): raise ValueError("el destino debe ser una carpeta")
        dst = os.path.join(dest, os.path.basename(p))
        if os.path.exists(dst): raise ValueError("ya existe en el destino")
        if accion == "mover": shutil.move(p, dst)
        elif os.path.isdir(p): shutil.copytree(p, dst, symlinks=True)
        else: shutil.copy2(p, dst)
        return {"ok": True, "ruta": dst}
    if accion == "papelera":
        p = _chk(_real(d.get("ruta")), True)
        if d.get("confirm") is not True: return {"ok": False, "need_confirm": True, "error": "falta confirmar"}
        if p in (HOME, SDCARD, PAPELERA) or PAPELERA.startswith(p + os.sep): raise ValueError("esa carpeta no se puede quitar")
        return {"ok": True, "papelera": _a_papelera(p)}
    if accion == "guardar":
        p = _chk(_real(d.get("ruta")), True)
        if os.path.exists(p): shutil.copy2(p, p + ".bak-explorador")
        with open(p, "w", encoding="utf-8") as fh: fh.write(str(d.get("texto", "")))
        return {"ok": True, "respaldo": os.path.exists(p + ".bak-explorador")}
    return {"ok": False, "error": "acción desconocida"}

def subir(carpeta, nombre, rfile, n):
    base = _chk(_real(carpeta), True); nom = _nombre_ok(os.path.basename(nombre or ""))
    dst = _chk(os.path.join(base, nom), True)
    if os.path.exists(dst):
        r, e = os.path.splitext(nom); dst = os.path.join(base, "%s-%s%s" % (r, time.strftime("%H%M%S"), e))
    with open(dst, "wb") as fh:
        left = n
        while left > 0:
            c = rfile.read(min(1 << 20, left))
            if not c: break
            fh.write(c); left -= len(c)
    return {"ok": True, "ruta": dst}


# 07/12 11:10 GROK: ficha de apps con capturas y «para qué sirve» (FitoGF 10:58)
import json as _json, html as _html, urllib.request as _ur, urllib.error as _ue
FICHAS = os.path.join(HOME, ".waix", "fichas_apps")
_UA = "Mozilla/5.0 (Linux; Android 13; Pixel) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36"
PARA = {"apk": "instalar una aplicación en el teléfono.", "zip": "guardar varios archivos juntos y comprimidos para que ocupen menos.",
        "pdf": "leer o imprimir un documento tal como fue diseñado.", "gguf": "es el «cerebro» de un modelo de IA local (como el de Waix).",
        "docx": "documento de texto de Word.", "xlsx": "planilla de cálculo de Excel.", "pptx": "presentación de diapositivas de PowerPoint.",
        "epub": "libro electrónico para leer en el teléfono.", "db": "base de datos: guarda información ordenada que usa un programa.",
        "sqlite": "base de datos: guarda información ordenada que usa un programa.", "ttf": "tipo de letra (fuente) para textos.",
        "otf": "tipo de letra (fuente) para textos.", "tar": "paquete con varios archivos juntos (muy usado en Linux).",
        "gz": "archivo comprimido para que ocupe menos.", "xz": "archivo comprimido para que ocupe menos.", "so": "pieza de programa que usan otras apps; no se abre sola.",
        "bin": "datos de un programa; normalmente no se abre a mano.", "onnx": "modelo de IA (por ejemplo, de voz o visión).", "jar": "programa de Java."}
_describir_orig = describir
def describir(p):
    out = _describir_orig(p)
    n = os.path.basename(p); e = n.rsplit(".", 1)[-1].lower() if "." in n else ""
    if PARA.get(e): out["para_que"] = PARA[e]
    return out

def _get(url, n=4000000):
    req = _ur.Request(url, headers={"User-Agent": _UA, "Accept-Language": "es-419,es;q=0.9"})
    with _ur.urlopen(req, timeout=15) as r: return r.read(n)

def _txt(h):
    h = re.sub(r"<br\s*/?>|</p>|</li>", "\n", h, flags=re.I); h = re.sub(r"<[^>]+>", "", h)
    h = _html.unescape(h); h = re.sub(r"[ \t]+", " ", h); h = re.sub(r"\n\s*\n\s*\n+", "\n\n", h)
    return h.strip()

def _apk_info(p):
    import subprocess
    r = subprocess.run(["aapt", "dump", "badging", p], capture_output=True, text=True, timeout=20).stdout
    k = re.search(r"package: name='([^']*)'", r); m = re.search(r"application-label(?:-es)?:'([^']*)'", r)
    ics = re.findall(r"application-icon-(\d+):'([^']*)'", r)
    ic = sorted(ics, key=lambda x: int(x[0]))[-1][1] if ics else ""
    return {"pkg": k.group(1) if k else "", "app": m.group(1) if m else "", "icono_zip": ic}

def _guardar_img(url, destino):
    try:
        b = _get(url, 3000000)
        if len(b) < 500: return ""
        ext = ".webp" if b[:4] == b"RIFF" else (".jpg" if b[:2] == b"\xff\xd8" else ".png")
        with open(destino + ext, "wb") as f: f.write(b)
        return destino + ext
    except Exception:
        return ""

def ficha(ruta):
    p = _chk(_real(ruta))
    if not p.lower().endswith(".apk") or not os.path.isfile(p): return {"ok": True, "hay": False}
    info = _apk_info(p); pkg = info["pkg"]
    if not pkg: return {"ok": True, "hay": False}
    d = os.path.join(FICHAS, re.sub(r"[^\w.]", "_", pkg)); js = os.path.join(d, "ficha.json")
    if os.path.isfile(js):
        with open(js) as fh: f = _json.load(fh)
        f.update({"ok": True, "hay": True, "guardada": True}); return f
    os.makedirs(d, exist_ok=True)
    f = {"paquete": pkg, "app": info["app"], "resumen": "", "descripcion": "", "capturas": [], "icono": "", "fuente": "", "url": ""}
    ic = info["icono_zip"]
    if ic.endswith((".png", ".webp")):
        try:
            import zipfile
            with zipfile.ZipFile(p) as z: b = z.read(ic)
            f["icono"] = os.path.join(d, "icono" + os.path.splitext(ic)[1])
            with open(f["icono"], "wb") as fh: fh.write(b)
        except Exception: f["icono"] = ""
    shots = []; red = False
    try:
        u = "https://f-droid.org/es/packages/%s/" % pkg
        h = _get(u).decode("utf-8", "replace"); red = True
        m = re.search(r'class="package-summary"[^>]*>(.*?)</div>', h, re.S); f["resumen"] = _txt(m.group(1)) if m else ""
        m = re.search(r'class="package-description"[^>]*>(.*?)</div>', h, re.S); f["descripcion"] = _txt(m.group(1))[:1800] if m else ""
        shots = re.findall(r'<img src="(https://f-droid\.org/repo/[^"]+/phoneScreenshots/[^"]+)"', h)
        if not f["icono"]:
            m = re.search(r'package-icon" src="([^"]+)"', h)
            if m: f["icono"] = _guardar_img(m.group(1), os.path.join(d, "icono"))
        f["fuente"], f["url"] = "F-Droid", u
    except _ue.HTTPError: red = True
    except Exception: pass
    if not f["descripcion"] and red:
        try:
            u = "https://play.google.com/store/apps/details?id=%s&hl=es_419&gl=US" % pkg
            h = _get(u).decode("utf-8", "replace")
            m = re.search(r'<meta[^>]*og:description"[^>]*content="([^"]*)"', h) or re.search(r'<meta[^>]*name="description"[^>]*content="([^"]*)"', h)
            if m: f["resumen"] = _html.unescape(m.group(1))
            m = re.search(r'<div class="bARER"[^>]*>(.*?)</div>', h, re.S) or re.search(r'data-g-id="description"[^>]*>(.*?)</div>', h, re.S)
            f["descripcion"] = _txt(m.group(1))[:1800] if m else ""
            for tag in re.findall(r"<img[^>]+>", h):
                if re.search(r'alt="[^"]*(captura|Screenshot)[^"]*"', tag, re.I):
                    s = re.search(r'src="(https://play-lh\.googleusercontent\.com/[^"=]+)', tag)
                    if s and s.group(1) + "=h900" not in shots: shots.append(s.group(1) + "=h900")
            if not f["icono"]:
                m = re.search(r'<meta[^>]*og:image"[^>]*content="([^"]+)"', h)
                if m: f["icono"] = _guardar_img(m.group(1), os.path.join(d, "icono"))
            if f["resumen"] or shots: f["fuente"], f["url"] = "Google Play", u.split("&")[0]
        except Exception: pass
    for i, s in enumerate(shots[:4]):
        r = _guardar_img(s, os.path.join(d, "captura-%d" % (i + 1)))
        if r: f["capturas"].append(r)
    if not red and not f["resumen"]:
        f.update({"ok": True, "hay": False, "sin_internet": True}); return f
    with open(js, "w") as fh: _json.dump(f, fh, ensure_ascii=False, indent=1)
    f.update({"ok": True, "hay": bool(f["resumen"] or f["descripcion"] or f["capturas"]), "guardada": False}); return f

_api_get_orig = api_get
def api_get(path, q):
    if path.endswith("/ficha"): return ficha((q.get("ruta") or [""])[0])
    return _api_get_orig(path, q)
