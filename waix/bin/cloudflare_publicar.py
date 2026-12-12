#!/data/data/com.termux/files/usr/bin/python3
# Publica páginas en Cloudflare Workers (plan gratis).
# La llave se lee de un archivo privado y nunca se imprime.
"""Uso:
  python ~/waix/bin/cloudflare_publicar.py publicar <nombre> <archivo.html|carpeta>
  python ~/waix/bin/cloudflare_publicar.py listar
  python ~/waix/bin/cloudflare_publicar.py borrar <nombre>
  python ~/waix/bin/cloudflare_publicar.py borrar <nombre> --confirmar
"""
from __future__ import print_function

import json
import mimetypes
import os
import re
import sys
import uuid
import urllib.error
import urllib.request

H = os.path.expanduser
TOKEN_PATH = H("~/.waix/cloudflare_token")
CFG_PATH = H("~/.waix/cloudflare.json")
API = "https://api.cloudflare.com/client/v4"
MAX_BYTES = 2_500_000
SKIP_NAME = re.compile(
    r"(^|/)(\.|__pycache__|.*\.(bak|aprobado_paso\d*|ultimo_aprobado|origen)(/|$)|.*\.bak-)",
    re.I,
)
NAME_OK = re.compile(r"^[a-z0-9_][a-z0-9-_]*$")


def _limpiar_error(s):
    """Quita posibles secretos de un texto de error."""
    s = s or ""
    s = re.sub(r"(?i)(authorization|bearer|x-auth-key)\s*[:=]\s*\S+", r"\1: [oculto]", s)
    s = re.sub(r"cf(?:ut|at|k|oat)_[A-Za-z0-9]+", "[llave]", s)
    return s


def _leer_llave():
    try:
        with open(TOKEN_PATH, "r", encoding="utf-8") as f:
            t = f.read().strip()
    except FileNotFoundError:
        raise SystemExit(
            "Falta la llave de publicación en el teléfono. "
            "Pídasela a GROK o a FitoGF. Nunca la escriba en el Consejo."
        )
    except OSError:
        raise SystemExit("No pude leer el archivo de la llave de publicación.")
    if not t:
        raise SystemExit(
            "El archivo de la llave está vacío. Pida una llave nueva. No la escriba en el Consejo."
        )
    if t.startswith("cfk_"):
        raise SystemExit(
            "La llave guardada no sirve para este programa "
            "(es la llave general de la cuenta, no el token de publicar páginas). "
            "Pida a FitoGF el token de «Edit Cloudflare Workers». No la escriba en el Consejo."
        )
    return t


def _cfg():
    try:
        with open(CFG_PATH, "r", encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        d = {}
    if not isinstance(d, dict):
        d = {}
    return d


def _guardar_cfg(d):
    os.makedirs(os.path.dirname(CFG_PATH), exist_ok=True)
    tmp = CFG_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, CFG_PATH)


def _nombre(n):
    n = (n or "").strip().lower()
    n = n.replace(" ", "-")
    if n.startswith("https://"):
        n = n.split("/")[2].split(".")[0]
    if not n.startswith("waix-"):
        n = "waix-" + n.lstrip("-")
    n = re.sub(r"[^a-z0-9-_]", "-", n)
    n = re.sub(r"-{2,}", "-", n).strip("-")
    if not NAME_OK.match(n) or len(n) < 6:
        raise SystemExit("Nombre no válido. Use letras minúsculas, números o guiones, y que empiece con waix-.")
    return n


def _url(nombre, sub):
    return "https://%s.%s.workers.dev" % (nombre, sub)


def _api(method, path, token, data=None, content_type=None):
    url = API + path
    headers = {
        "Authorization": "Bearer " + token,
        "User-Agent": "waix-cloudflare-publicar",
    }
    body = data
    if body is not None and content_type:
        headers["Content-Type"] = content_type
        if isinstance(body, str):
            body = body.encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            code = r.getcode()
    except urllib.error.HTTPError as e:
        raw = e.read() if e.fp else b""
        code = e.code
    except urllib.error.URLError as e:
        raise SystemExit("No pude hablar con Cloudflare: %s" % _limpiar_error(str(e.reason)))
    text = raw.decode("utf-8", "replace") if raw else ""
    try:
        parsed = json.loads(text) if text else {}
    except ValueError:
        parsed = {"success": False, "errors": [{"message": "respuesta no JSON"}], "raw_len": len(text)}
    if not isinstance(parsed, dict):
        parsed = {"success": False, "errors": [{"message": "respuesta inesperada"}]}
    parsed["_http"] = code
    return parsed


def _errores(d):
    errs = d.get("errors") or []
    msgs = []
    for e in errs:
        if isinstance(e, dict):
            msgs.append("%s" % (e.get("message") or e.get("code") or e))
        else:
            msgs.append(str(e))
    if not msgs and not d.get("success"):
        msgs.append("falló (HTTP %s)" % d.get("_http"))
    return "; ".join(_limpiar_error(m) for m in msgs) or "error desconocido"


def _cuenta(token, cfg):
    acc = (cfg.get("account_id") or "").strip()
    sub = (cfg.get("subdomain") or "").strip()
    if not acc:
        d = _api("GET", "/accounts", token)
        if not d.get("success"):
            raise SystemExit("No pude leer la cuenta de Cloudflare: %s" % _errores(d))
        accs = d.get("result") or []
        if not accs:
            raise SystemExit("Esta llave no ve ninguna cuenta de Cloudflare.")
        acc = accs[0].get("id") or ""
        if not acc:
            raise SystemExit("No encontré el identificador de la cuenta.")
        cfg["account_id"] = acc
        _guardar_cfg(cfg)
    if not sub:
        d = _api("GET", "/accounts/%s/workers/subdomain" % acc, token)
        if d.get("success"):
            sub = ((d.get("result") or {}).get("subdomain") or "").strip()
            if sub:
                cfg["subdomain"] = sub
                _guardar_cfg(cfg)
        if not sub:
            raise SystemExit(
                "Falta el subdominio workers.dev en ~/.waix/cloudflare.json. "
                "Sin eso no puedo armar la URL pública."
            )
    return acc, sub


def _multipart(parts):
    boundary = "----WaixForm" + uuid.uuid4().hex
    chunks = []
    for name, filename, ctype, body in parts:
        if isinstance(body, str):
            body = body.encode("utf-8")
        lines = ["--" + boundary]
        if filename:
            lines.append('Content-Disposition: form-data; name="%s"; filename="%s"' % (name, filename))
        else:
            lines.append('Content-Disposition: form-data; name="%s"' % name)
        if ctype:
            lines.append("Content-Type: %s" % ctype)
        lines.append("")
        chunks.append(("\r\n".join(lines) + "\r\n").encode("utf-8") + body + b"\r\n")
    chunks.append(("--%s--\r\n" % boundary).encode("utf-8"))
    return b"".join(chunks), "multipart/form-data; boundary=%s" % boundary


def _mime(ruta, nombre):
    t, _ = mimetypes.guess_type(nombre)
    if not t:
        ext = os.path.splitext(nombre)[1].lower()
        t = {
            ".html": "text/html",
            ".htm": "text/html",
            ".js": "text/javascript",
            ".css": "text/css",
            ".json": "application/json",
            ".svg": "image/svg+xml",
            ".txt": "text/plain",
            ".md": "text/plain",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".gif": "image/gif",
            ".webp": "image/webp",
            ".ico": "image/x-icon",
            ".woff": "font/woff",
            ".woff2": "font/woff2",
        }.get(ext, "application/octet-stream")
    if t.startswith("text/") and "charset" not in t:
        t += "; charset=utf-8"
    if t == "application/javascript":
        t = "text/javascript; charset=utf-8"
    if t == "text/javascript":
        t += "; charset=utf-8"
    if t == "text/html":
        t += "; charset=utf-8"
    return t


def _es_texto(mime):
    m = (mime or "").split(";")[0].strip().lower()
    return m.startswith("text/") or m in (
        "application/javascript",
        "application/json",
        "image/svg+xml",
        "application/xml",
    )


def _omitir(ruta, raiz):
    rel = os.path.relpath(ruta, raiz).replace("\\", "/")
    base = os.path.basename(ruta)
    if base.startswith("."):
        return True
    if SKIP_NAME.search(rel) or SKIP_NAME.search(base):
        return True
    if base.endswith((".ultimo_aprobado", ".origen")) or ".aprobado_" in base:
        return True
    if base.endswith(".bak") or ".bak-" in base or base.endswith(".ultimo_aprobado.origen"):
        return True
    return False


def _recoger(origen):
    origen = os.path.abspath(os.path.expanduser(origen))
    if not os.path.exists(origen):
        raise SystemExit("No encuentro el archivo o la carpeta: %s" % origen)
    archivos = []
    if os.path.isfile(origen):
        archivos.append((os.path.basename(origen), origen))
        raiz = os.path.dirname(origen)
    else:
        raiz = origen
        for dirpath, dirnames, filenames in os.walk(origen):
            dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__") and not d.startswith(".")]
            for fn in filenames:
                full = os.path.join(dirpath, fn)
                if _omitir(full, raiz):
                    continue
                rel = os.path.relpath(full, raiz).replace("\\", "/")
                archivos.append((rel, full))
    if not archivos:
        raise SystemExit("No hay archivos para publicar en %s" % origen)
    total = 0
    items = []
    for rel, full in archivos:
        size = os.path.getsize(full)
        total += size
        if total > MAX_BYTES:
            raise SystemExit(
                "El contenido pesa más de lo razonable para el plan gratis (tope aproximado 2,5 MB)."
            )
        mime = _mime(full, rel)
        if _es_texto(mime):
            with open(full, "r", encoding="utf-8", errors="replace") as f:
                data = f.read()
            items.append({"path": rel, "mime": mime, "text": data})
        else:
            import base64
            with open(full, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            items.append({"path": rel, "mime": mime, "b64": b64})
    return items


def _indice_default(items):
    paths = [i["path"] for i in items]
    for cand in ("index.html", "index.htm", "jugar.html"):
        if cand in paths:
            return cand
    htmls = [p for p in paths if p.lower().endswith((".html", ".htm"))]
    if len(htmls) == 1:
        return htmls[0]
    if htmls:
        return htmls[0]
    return paths[0]


def _indice_html(items, default):
    filas = []
    for i in items:
        p = i["path"]
        filas.append('<li><a href="/%s">%s</a></li>' % (p, p))
    return (
        "<!DOCTYPE html><html lang=\"es\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>Índice</title></head><body>"
        "<h1>Archivos publicados</h1><ul>%s</ul>"
        "<p>Inicio: <a href=\"/%s\">%s</a></p>"
        "</body></html>"
    ) % ("".join(filas), default, default)


def _worker_js(items):
    default = _indice_default(items)
    paths = {i["path"] for i in items}
    if "index.html" not in paths and default.endswith((".html", ".htm")):
        # Si no hay index.html, el inicio (/) sirve el documento principal.
        pass
    files_obj = {}
    for i in items:
        if "text" in i:
            files_obj[i["path"]] = {"t": i["mime"], "d": i["text"]}
        else:
            files_obj[i["path"]] = {"t": i["mime"], "b64": i["b64"]}
    if "index.html" not in files_obj:
        files_obj["__indice.html"] = {
            "t": "text/html; charset=utf-8",
            "d": _indice_html(items, default),
        }
        fallback = "__indice.html"
    else:
        fallback = "index.html"
    payload = {
        "files": files_obj,
        "default": default,
        "fallback": fallback,
    }
    # JSON es un literal válido en JS.
    return (
        "const DATA = %s;\n"
        "function buscar(p) {\n"
        "  if (p.startsWith('/')) p = p.slice(1);\n"
        "  if (DATA.files[p]) return DATA.files[p];\n"
        "  if (!p || p.endsWith('/')) {\n"
        "    const a = p + 'index.html';\n"
        "    if (DATA.files[a]) return DATA.files[a];\n"
        "    if (DATA.files[DATA.default]) return DATA.files[DATA.default];\n"
        "    return DATA.files[DATA.fallback];\n"
        "  }\n"
        "  if (DATA.files[DATA.default] && (p === '' || p === 'index.html')) return DATA.files[DATA.default];\n"
        "  return null;\n"
        "}\n"
        "export default {\n"
        "  async fetch(request) {\n"
        "    const url = new URL(request.url);\n"
        "    const found = buscar(url.pathname);\n"
        "    if (!found) return new Response('No encontrado', { status: 404, headers: { 'content-type': 'text/plain; charset=utf-8' } });\n"
        "    let body;\n"
        "    if (found.b64) {\n"
        "      const bin = atob(found.b64);\n"
        "      const arr = new Uint8Array(bin.length);\n"
        "      for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);\n"
        "      body = arr;\n"
        "    } else {\n"
        "      body = found.d;\n"
        "    }\n"
        "    return new Response(body, { headers: { 'content-type': found.t || 'application/octet-stream', 'cache-control': 'public, max-age=60' } });\n"
        "  }\n"
        "};\n"
    ) % json.dumps(payload, ensure_ascii=False)


def cmd_publicar(nombre, origen):
    nombre = _nombre(nombre)
    items = _recoger(origen)
    token = _leer_llave()
    cfg = _cfg()
    acc, sub = _cuenta(token, cfg)
    code = _worker_js(items)
    metadata = json.dumps({
        "main_module": "worker.js",
        "compatibility_date": "2024-11-01",
        "usage_model": "standard",
    })
    body, ctype = _multipart([
        ("metadata", None, "application/json", metadata),
        ("worker.js", "worker.js", "application/javascript+module", code),
    ])
    d = _api(
        "PUT",
        "/accounts/%s/workers/scripts/%s" % (acc, nombre),
        token,
        data=body,
        content_type=ctype,
    )
    if not d.get("success"):
        raise SystemExit("No pude publicar %s: %s" % (nombre, _errores(d)))
    en = _api(
        "POST",
        "/accounts/%s/workers/scripts/%s/subdomain" % (acc, nombre),
        token,
        data=json.dumps({"enabled": True}),
        content_type="application/json",
    )
    if not en.get("success"):
        # La carga funcionó, pero puede faltar el subdominio del script.
        print("Publicado, pero no pude activar la URL pública: %s" % _errores(en))
    url = _url(nombre, sub)
    print("Publicado: %s" % url)
    print("Archivos: %s" % ", ".join(i["path"] for i in items))
    return 0


def cmd_listar():
    token = _leer_llave()
    cfg = _cfg()
    acc, sub = _cuenta(token, cfg)
    d = _api("GET", "/accounts/%s/workers/scripts" % acc, token)
    if not d.get("success"):
        raise SystemExit("No pude listar las páginas: %s" % _errores(d))
    rows = d.get("result") or []
    waix = [r for r in rows if str((r or {}).get("id") or "").startswith("waix-")]
    otros = [r for r in rows if r not in waix]
    if not rows:
        print("No hay páginas publicadas.")
        return 0
    print("Páginas de Waix:")
    for r in waix:
        n = r.get("id")
        print("  %s  %s" % (n, _url(n, sub)))
    if not waix:
        print("  (ninguna con nombre waix-)")
    if otros:
        print("Otras (no las toco): %s" % ", ".join(r.get("id") or "?" for r in otros))
    return 0


def cmd_borrar(nombre, confirmar):
    nombre = _nombre(nombre)
    if not confirmar:
        print("Borrar una página requiere el OK de FitoGF.")
        print("Si ya lo tiene, confirme así:")
        print("  python ~/waix/bin/cloudflare_publicar.py borrar %s --confirmar" % nombre)
        return 2
    token = _leer_llave()
    cfg = _cfg()
    acc, sub = _cuenta(token, cfg)
    d = _api("DELETE", "/accounts/%s/workers/scripts/%s" % (acc, nombre), token)
    if d.get("_http") in (200, 201, 204) and (d.get("success") in (True, None) or not d.get("errors")):
        print("Borrada: %s" % nombre)
        print("Ya no debería estar en %s" % _url(nombre, sub))
        return 0
    if not d.get("success"):
        raise SystemExit("No pude borrar %s: %s" % (nombre, _errores(d)))
    print("Borrada: %s" % nombre)
    return 0


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help", "ayuda"):
        print(__doc__.strip())
        return 0
    cmd = argv[1].lower()
    if cmd == "publicar":
        if len(argv) < 4:
            raise SystemExit("Uso: publicar <nombre> <archivo.html|carpeta>")
        return cmd_publicar(argv[2], argv[3])
    if cmd == "listar":
        return cmd_listar()
    if cmd == "borrar":
        if len(argv) < 3:
            raise SystemExit("Uso: borrar <nombre>   (requiere --confirmar y el OK de FitoGF)")
        confirmar = "--confirmar" in argv[3:] or argv[-1] == "--confirmar"
        return cmd_borrar(argv[2], confirmar)
    raise SystemExit("Comando no conocido. Use publicar, listar o borrar.")


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv) or 0)
    except SystemExit:
        raise
    except Exception as e:
        sys.exit("Error: %s" % _limpiar_error(str(e)))
