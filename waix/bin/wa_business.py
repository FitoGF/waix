#!/data/data/com.termux/files/usr/bin/python3
# WhatsApp Business Cloud API, desde el teléfono.
# La llave se lee de un archivo privado y nunca se imprime.
# Enviar un mensaje siempre exige --confirmar y el OK de FitoGF.
"""Uso:
  python ~/waix/bin/wa_business.py estado
  python ~/waix/bin/wa_business.py plantillas
  python ~/waix/bin/wa_business.py enviar <numero> <texto> --confirmar
  python ~/waix/bin/wa_business.py enviar_plantilla <numero> <plantilla> [idioma] --confirmar
  python ~/waix/bin/wa_business.py leer [--marcar]
"""
from __future__ import print_function

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

H = os.path.expanduser
TOKEN_PATH = H("~/.waix/wa_business_token")
CFG_PATH = H("~/.waix/wa_business.json")
API = "https://graph.facebook.com/v21.0"
OK_MSG = "necesita el OK de FitoGF"


def _limpiar(s):
    s = s or ""
    s = re.sub(r"(?i)(authorization|bearer|access_token)\s*[:=]\s*\S+", r"\1: [oculto]", s)
    s = re.sub(r"EAA[A-Za-z0-9]+", "[llave]", s)
    s = re.sub(r"cf(?:ut|at|k|oat)_[A-Za-z0-9]+", "[llave]", s)
    return s


def _leer_llave():
    try:
        with open(TOKEN_PATH, "r", encoding="utf-8") as f:
            t = f.read().strip()
    except FileNotFoundError:
        raise SystemExit(
            "Falta la llave de WhatsApp Business en el teléfono. "
            "Pídasela a GROK o a FitoGF. Nunca la escriba en el Consejo."
        )
    except OSError:
        raise SystemExit("No pude leer el archivo de la llave de WhatsApp Business.")
    if not t:
        raise SystemExit(
            "El archivo de la llave está vacío. Pida una llave nueva. No la escriba en el Consejo."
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


def _ids():
    c = _cfg()
    phone = str(c.get("phone_number_id") or "").strip()
    waba = str(c.get("waba_id") or "").strip()
    if not phone or not waba:
        raise SystemExit(
            "Faltan los identificadores en ~/.waix/wa_business.json (phone_number_id y waba_id)."
        )
    return phone, waba


def _api(method, path, token, data=None, query=None):
    url = API + path
    if query:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(query)
    headers = {
        "Authorization": "Bearer " + token,
        "User-Agent": "waix-wa-business",
    }
    body = data
    if body is not None:
        headers["Content-Type"] = "application/json"
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode("utf-8")
        elif isinstance(body, str):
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
        raise SystemExit("No pude hablar con WhatsApp Business: %s" % _limpiar(str(e.reason)))
    text = raw.decode("utf-8", "replace") if raw else ""
    try:
        parsed = json.loads(text) if text else {}
    except ValueError:
        parsed = {"error": {"message": "respuesta no JSON"}}
    if not isinstance(parsed, dict):
        parsed = {"error": {"message": "respuesta inesperada"}}
    parsed["_http"] = code
    return parsed


def _error_meta(d):
    err = d.get("error") or {}
    if not isinstance(err, dict):
        return _limpiar(str(err) or "error desconocido")
    msg = err.get("error_user_msg") or err.get("message") or "error de Meta"
    code = err.get("code")
    sub = err.get("error_subcode")
    parts = [_limpiar(str(msg))]
    if code is not None:
        parts.append("código %s" % code)
        if sub is not None:
            parts[-1] += "/%s" % sub
    blob = " ".join(str(x).lower() for x in (msg, err.get("message"), err.get("type"), code, sub) if x is not None)
    if (
        str(code) in ("131047", "131057")
        or "24 hour" in blob
        or "24-hour" in blob
        or "24 horas" in blob
        or "re-engagement" in blob
        or "reengagement" in blob
        or "outside the" in blob and "window" in blob
    ):
        parts.append(
            "El texto libre solo se puede enviar si esa persona escribió en las últimas 24 horas; "
            "si no, hay que usar una plantilla aprobada."
        )
    return " ".join(parts)


def _pedir_ok(accion):
    print("Enviar un mensaje por WhatsApp Business %s." % OK_MSG)
    print("Si ya lo tiene, confirme así:")
    print("  python ~/waix/bin/wa_business.py %s --confirmar" % accion)
    return 2


def _numero(n):
    n = (n or "").strip()
    n = re.sub(r"[^\d+]", "", n)
    if n.startswith("00"):
        n = n[2:]
    n = n.lstrip("+")
    n = re.sub(r"\D", "", n)
    if len(n) < 8:
        raise SystemExit("El número no parece válido. Use el código de país, por ejemplo 5548...")
    return n


def cmd_estado():
    token = _leer_llave()
    phone, waba = _ids()
    d = _api(
        "GET",
        "/%s" % phone,
        token,
        query={
            "fields": ",".join([
                "display_phone_number",
                "verified_name",
                "code_verification_status",
                "quality_rating",
                "platform_type",
                "status",
                "messaging_limit_tier",
                "name_status",
                "new_name_status",
                "search_visibility",
                "is_official_business_account",
                "account_mode",
            ])
        },
    )
    if d.get("error"):
        raise SystemExit("No pude leer el estado: %s" % _error_meta(d))
    w = _api(
        "GET",
        "/%s" % waba,
        token,
        query={
            "fields": "id,name,account_review_status,business_verification_status,ownership_type"
        },
    )
    print("Número: %s" % (d.get("display_phone_number") or "?"))
    print("Nombre visible: %s" % (d.get("verified_name") or "?"))
    print("Estado del número: %s" % (d.get("status") or "?"))
    print("Verificación del código: %s" % (d.get("code_verification_status") or "?"))
    print("Estado del nombre: %s" % (d.get("name_status") or "?"))
    print("Solicitud de nombre nuevo: %s" % (d.get("new_name_status") or "?"))
    print("Calidad: %s" % (d.get("quality_rating") or "?"))
    print("Plataforma: %s" % (d.get("platform_type") or "?"))
    print("Modo: %s" % (d.get("account_mode") or "?"))
    print("Límite de mensajes: %s" % (d.get("messaging_limit_tier") or "no informado"))
    if not w.get("error"):
        print("Cuenta Business: %s" % (w.get("name") or waba))
        print("Revisión de la cuenta: %s" % (w.get("account_review_status") or "?"))
        print("Verificación de la empresa: %s" % (w.get("business_verification_status") or "?"))
    if (d.get("new_name_status") or "").upper() == "DECLINED":
        print("Aviso: Meta rechazó el nombre visible. Hay que proponer otro.")
    if (d.get("code_verification_status") or "").upper() == "EXPIRED":
        print("Aviso: la verificación del número está vencida. Hay que volver a verificarlo.")
    return 0


def cmd_plantillas():
    token = _leer_llave()
    _phone, waba = _ids()
    d = _api("GET", "/%s/message_templates" % waba, token, query={"limit": 100})
    if d.get("error"):
        raise SystemExit("No pude listar las plantillas: %s" % _error_meta(d))
    rows = d.get("data") or []
    if not rows:
        print("No hay plantillas.")
        return 0
    aprobadas = [r for r in rows if (r.get("status") or "").upper() == "APPROVED"]
    print("Plantillas: %s (aprobadas: %s)" % (len(rows), len(aprobadas)))
    for r in rows:
        nombre = r.get("name") or "?"
        estado = r.get("status") or "?"
        lang = r.get("language") or "?"
        cat = r.get("category") or "?"
        razon = r.get("rejected_reason")
        linea = "  %s  [%s]  idioma=%s  categoría=%s" % (nombre, estado, lang, cat)
        if razon:
            linea += "  motivo=%s" % razon
        print(linea)
        for c in r.get("components") or []:
            typ = (c.get("type") or "").upper()
            text = (c.get("text") or "").strip()
            if typ in ("BODY", "HEADER", "FOOTER") and text:
                print("    %s: %s" % (typ, text.replace("\n", " ")[:180]))
    return 0


def _separar_confirmar(argv):
    confirmar = "--confirmar" in argv
    return [a for a in argv if a != "--confirmar"], confirmar



def _entrada_url():
    c = _cfg()
    return (c.get("entrada_url") or "").strip().rstrip("/")


def _leer_clave_entrada():
    path = H("~/.waix/wa_entrada_clave")
    try:
        with open(path, "r", encoding="utf-8") as f:
            t = f.read().strip()
    except FileNotFoundError:
        raise SystemExit(
            "Falta la clave para leer los mensajes entrantes. Pídasela a GROK. No la escriba en el Consejo."
        )
    except OSError:
        raise SystemExit("No pude leer la clave de entrada.")
    if not t:
        raise SystemExit("La clave de entrada está vacía. Pida una nueva. No la escriba en el Consejo.")
    return t


def cmd_leer(marcar=False):
    url = _entrada_url()
    if not url:
        raise SystemExit("Falta entrada_url en ~/.waix/wa_business.json.")
    clave = _leer_clave_entrada()
    q = "/leer?marcar=1" if marcar else "/leer"
    req = urllib.request.Request(
        url + q,
        headers={
            "Authorization": "Bearer " + clave,
            "User-Agent": "waix-wa-business",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            raw = r.read().decode("utf-8", "replace")
            code = r.getcode()
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace") if e.fp else ""
        code = e.code
    except urllib.error.URLError as e:
        raise SystemExit("No pude consultar la recepción: %s" % _limpiar(str(e.reason)))
    try:
        d = json.loads(raw) if raw else {}
    except ValueError:
        raise SystemExit("La recepción no respondió bien (HTTP %s)." % code)
    if code >= 400 or d.get("error"):
        raise SystemExit("No pude leer los mensajes: %s" % _limpiar(str(d.get("error") or ("HTTP %s" % code))))
    nuevos = d.get("nuevos") or []
    estados = d.get("estados") or []
    if not nuevos and not estados:
        print("No hay mensajes nuevos.")
        return 0
    if nuevos:
        print("Mensajes nuevos: %s" % len(nuevos))
        for m in nuevos:
            de = m.get("nombre") or m.get("de") or "?"
            texto = m.get("texto") or ""
            print("  de %s: %s" % (de, texto))
    if estados:
        print("Estados: %s" % len(estados))
        for s in estados:
            print("  %s → %s" % (s.get("id") or "?", s.get("estado") or "?"))
    if marcar:
        print("Marcados como leídos.")
    return 0


def cmd_enviar(args, confirmar):
    if len(args) < 2:
        raise SystemExit("Uso: enviar <numero> <texto> --confirmar")
    numero = _numero(args[0])
    texto = " ".join(args[1:]).strip()
    if not texto:
        raise SystemExit("Falta el texto del mensaje.")
    if not confirmar:
        return _pedir_ok("enviar %s \"%s\"" % (numero, texto[:40]))
    token = _leer_llave()
    phone, _waba = _ids()
    d = _api(
        "POST",
        "/%s/messages" % phone,
        token,
        data={
            "messaging_product": "whatsapp",
            "to": numero,
            "type": "text",
            "text": {"body": texto, "preview_url": False},
        },
    )
    if d.get("error") or d.get("_http", 200) >= 400:
        raise SystemExit("No pude enviar el mensaje: %s" % _error_meta(d))
    mid = ((d.get("messages") or [{}])[0] or {}).get("id") or "?"
    print("Mensaje enviado a %s (id %s)." % (numero, mid))
    return 0


def cmd_enviar_plantilla(args, confirmar):
    if len(args) < 2:
        raise SystemExit("Uso: enviar_plantilla <numero> <plantilla> [idioma] --confirmar")
    numero = _numero(args[0])
    plantilla = (args[1] or "").strip()
    idioma = (args[2] if len(args) > 2 else "en_US").strip() or "en_US"
    if not plantilla:
        raise SystemExit("Falta el nombre de la plantilla.")
    if not confirmar:
        return _pedir_ok("enviar_plantilla %s %s %s" % (numero, plantilla, idioma))
    token = _leer_llave()
    phone, _waba = _ids()
    d = _api(
        "POST",
        "/%s/messages" % phone,
        token,
        data={
            "messaging_product": "whatsapp",
            "to": numero,
            "type": "template",
            "template": {"name": plantilla, "language": {"code": idioma}},
        },
    )
    if d.get("error") or d.get("_http", 200) >= 400:
        raise SystemExit("No pude enviar la plantilla: %s" % _error_meta(d))
    mid = ((d.get("messages") or [{}])[0] or {}).get("id") or "?"
    print("Plantilla %s enviada a %s (id %s)." % (plantilla, numero, mid))
    return 0


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help", "ayuda"):
        print(__doc__.strip())
        print("Enviar un mensaje %s y la opción --confirmar." % OK_MSG)
        return 0
    cmd = argv[1].lower()
    rest, confirmar = _separar_confirmar(argv[2:])
    if cmd == "estado":
        return cmd_estado()
    if cmd == "plantillas":
        return cmd_plantillas()
    if cmd == "enviar":
        return cmd_enviar(rest, confirmar)
    if cmd in ("enviar_plantilla", "enviar-plantilla"):
        return cmd_enviar_plantilla(rest, confirmar)
    if cmd == "leer":
        return cmd_leer(marcar=("--marcar" in argv[2:]))
    raise SystemExit("Comando no conocido. Use estado, plantillas, enviar o enviar_plantilla.")


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv) or 0)
    except SystemExit:
        raise
    except Exception as e:
        sys.exit("Error: %s" % _limpiar(str(e)))
