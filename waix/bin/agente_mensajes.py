#!/data/data/com.termux/files/usr/bin/python3
"""Agenda, bandeja y agente bancario PLUTVS BANK (Waix).

Nada se envía solo: hace falta el OK de FitoGF (--confirmar o el botón Aprobar).
No imprime llaves. Archivos en ~/.waix (fuera del repo), modo 600.
"""
from __future__ import annotations

import fcntl
import json
import os
import re
import subprocess
import sys
import time
import uuid
import urllib.error
import urllib.parse
import urllib.request

H = os.path.expanduser
DIR = H("~/.waix")
AGENDA = os.path.join(DIR, "agenda.json")
BANDEJA = os.path.join(DIR, "bandeja.json")
VISTO = os.path.join(DIR, "bandeja_visto.json")
NORMAS_F = H("~/waix/bin/normas_agente_plutvs.md")
RATES_F = H("~/waix/cache/rates.txt")
FINANZAS_F = H("~/.waix/conocimiento_finanzas.md")
BIN = H("~/waix/bin")

CATEGORIAS = ("dueño", "cliente", "desconocido", "familiar", "amigo", "spam")
CON_BORRADOR = ("cliente", "desconocido")
DETENER_AUTO = ("cliente", "desconocido", "spam")
SILENCIO = ("dueño",)
VENTANA_S = 24 * 3600
STAMP_ZONA = "America/Sao_Paulo"

# Semillas pedidas por FitoGF el 27/11/2026.
SEMILLA = [
    {
        "id": "c-fitogf",
        "nombre": "FitoGF (FitoGF)",
        "categoria": "dueño",
        "whatsapp": ["55000000000"],
        "telegram": ["0000000000"],
        "notas": "Dueño de Waix. No tratar como cliente bancario ni enviar borradores de PLUTVS.",
    },
    {
        "id": "c-55000000000",
        "nombre": "55000000000",
        "categoria": "desconocido",
        "whatsapp": ["55000000000"],
        "telegram": [],
        "notas": "FitoGF 27/11: puede ser cliente o una empresa haciendo spam. Dejar como desconocido hasta que él lo clasifique.",
    },
]


def _chmod600(path):
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _atomic_write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    _chmod600(path)


def _lock_path(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lockf = open(path + ".lock", "a+")
    fcntl.flock(lockf.fileno(), fcntl.LOCK_EX)
    return lockf


def _load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default
    except Exception:
        return default


def _ahora():
    return time.time()


def _iso(ts=None):
    ts = _ahora() if ts is None else ts
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts)) + " " + STAMP_ZONA


def _norm_id(s):
    return re.sub(r"[^0-9A-Za-z_-]", "", str(s or "")).strip()


def _norm_wa(s):
    d = re.sub(r"\D", "", str(s or ""))
    if d.startswith("00"):
        d = d[2:]
    return d


def _nid():
    return "m-" + uuid.uuid4().hex[:12]


def _cid_nuevo(pref):
    return "c-" + (pref or uuid.uuid4().hex[:10])


# ---------- agenda ----------

def agenda_vacia():
    return {"version": 1, "actualizada": _iso(), "contactos": []}


def cargar_agenda():
    lock = _lock_path(AGENDA)
    try:
        d = _load_json(AGENDA, None)
        if not isinstance(d, dict) or "contactos" not in d:
            d = agenda_vacia()
            d["contactos"] = [dict(x) for x in SEMILLA]
            _atomic_write(AGENDA, d)
        return d
    finally:
        lock.close()


def guardar_agenda(d):
    d["actualizada"] = _iso()
    _atomic_write(AGENDA, d)


def asegurar_semilla():
    """Crea o completa la agenda sin pisar una clasificación ya hecha por FitoGF."""
    lock = _lock_path(AGENDA)
    try:
        d = _load_json(AGENDA, None)
        if not isinstance(d, dict) or "contactos" not in d:
            d = agenda_vacia()
            d["contactos"] = [dict(x) for x in SEMILLA]
            guardar_agenda(d)
            return d
        by_wa = {}
        by_tg = {}
        by_id = {}
        for c in d["contactos"]:
            by_id[c.get("id")] = c
            for w in c.get("whatsapp") or []:
                by_wa[_norm_wa(w)] = c
            for t in c.get("telegram") or []:
                by_tg[str(t)] = c
        cambiado = False
        for s in SEMILLA:
            existe = by_id.get(s["id"])
            if not existe:
                for w in s["whatsapp"]:
                    existe = by_wa.get(_norm_wa(w))
                    if existe:
                        break
            if not existe:
                for t in s["telegram"]:
                    existe = by_tg.get(str(t))
                    if existe:
                        break
            if not existe:
                d["contactos"].append(dict(s))
                cambiado = True
                continue
            # Completar ids que falten, no cambiar categoría ya puesta por FitoGF
            for w in s["whatsapp"]:
                w = _norm_wa(w)
                if w and w not in [_norm_wa(x) for x in (existe.get("whatsapp") or [])]:
                    existe.setdefault("whatsapp", []).append(w)
                    cambiado = True
            for t in s["telegram"]:
                t = str(t)
                if t and t not in [str(x) for x in (existe.get("telegram") or [])]:
                    existe.setdefault("telegram", []).append(t)
                    cambiado = True
            if s["id"] == "c-fitogf" and existe.get("categoria") != "dueño":
                existe["categoria"] = "dueño"
                existe["nombre"] = s["nombre"]
                cambiado = True
        if cambiado:
            guardar_agenda(d)
        else:
            _chmod600(AGENDA)
        return d
    finally:
        lock.close()


def _buscar(d, whatsapp=None, telegram=None, cid=None):
    if cid:
        for c in d["contactos"]:
            if c.get("id") == cid:
                return c
    if whatsapp:
        w = _norm_wa(whatsapp)
        for c in d["contactos"]:
            if w and w in [_norm_wa(x) for x in (c.get("whatsapp") or [])]:
                return c
    if telegram:
        t = str(telegram)
        for c in d["contactos"]:
            if t and t in [str(x) for x in (c.get("telegram") or [])]:
                return c
    return None


def find_or_create(canal, from_id, nombre=""):
    lock = _lock_path(AGENDA)
    try:
        d = _load_json(AGENDA, None)
        if not isinstance(d, dict) or "contactos" not in d:
            lock.close()
            d = asegurar_semilla()
            lock = _lock_path(AGENDA)
        kw = {"whatsapp": from_id} if canal == "whatsapp" else {"telegram": from_id}
        c = _buscar(d, **kw)
        if c:
            if nombre and (not c.get("nombre") or c.get("nombre") == (c.get("whatsapp") or [""])[0]):
                if nombre != c.get("nombre"):
                    c["nombre"] = nombre
                    guardar_agenda(d)
            return c
        ident = _norm_wa(from_id) if canal == "whatsapp" else _norm_id(from_id)
        c = {
            "id": _cid_nuevo(ident or "x"),
            "nombre": nombre or ident or "desconocido",
            "categoria": "desconocido",
            "whatsapp": [_norm_wa(from_id)] if canal == "whatsapp" and _norm_wa(from_id) else [],
            "telegram": [str(from_id)] if canal == "telegram" and from_id else [],
            "notas": "Alta automática. FitoGF aún no lo clasificó.",
            "alta": _iso(),
        }
        d["contactos"].append(c)
        guardar_agenda(d)
        return c
    finally:
        lock.close()


def clasificar(categoria, whatsapp=None, telegram=None, cid=None, nombre=None, notas=None):
    categoria = (categoria or "").strip().lower()
    if categoria in ("cliente conocido", "conocido"):
        categoria = "cliente"
    if categoria not in CATEGORIAS:
        return {"ok": False, "error": "categoría no válida. Use: " + ", ".join(CATEGORIAS)}
    lock = _lock_path(AGENDA)
    try:
        d = _load_json(AGENDA, None) or agenda_vacia()
        c = _buscar(d, whatsapp=whatsapp, telegram=telegram, cid=cid)
        if not c:
            if whatsapp:
                lock.close()
                c = find_or_create("whatsapp", whatsapp, nombre or "")
                lock = _lock_path(AGENDA)
                d = _load_json(AGENDA, agenda_vacia())
                c = _buscar(d, cid=c["id"])
            elif telegram:
                lock.close()
                c = find_or_create("telegram", telegram, nombre or "")
                lock = _lock_path(AGENDA)
                d = _load_json(AGENDA, agenda_vacia())
                c = _buscar(d, cid=c["id"])
            else:
                return {"ok": False, "error": "no encuentro ese contacto"}
        if categoria != "dueño" and c.get("categoria") == "dueño":
            return {"ok": False, "error": "no se cambia la categoría del dueño"}
        c["categoria"] = categoria
        if nombre:
            c["nombre"] = nombre
        if notas:
            c["notas"] = ((c.get("notas") or "") + " | " + notas).strip(" |")
        guardar_agenda(d)
        return {"ok": True, "contacto": c}
    finally:
        lock.close()


def listar_agenda():
    return asegurar_semilla().get("contactos") or []


# ---------- bandeja ----------

def cargar_bandeja():
    d = _load_json(BANDEJA, None)
    if not isinstance(d, dict) or "items" not in d:
        return {"version": 1, "items": []}
    return d


def guardar_bandeja(d):
    _atomic_write(BANDEJA, d)


def _visto_load():
    d = _load_json(VISTO, None)
    if not isinstance(d, dict):
        return {"ids": []}
    return d


def _ya_visto(clave):
    if not clave:
        return False
    return clave in set(_visto_load().get("ids") or [])


def _marcar_visto(clave):
    if not clave:
        return
    lock = _lock_path(VISTO)
    try:
        d = _visto_load()
        ids = d.setdefault("ids", [])
        if clave not in ids:
            ids.append(clave)
            if len(ids) > 4000:
                d["ids"] = ids[-3000:]
            _atomic_write(VISTO, d)
    finally:
        lock.close()


def item_por_id(mid):
    for it in cargar_bandeja().get("items") or []:
        if it.get("id") == mid:
            return it
    return None


def listar_bandeja(estado=None, limite=80, contacto_id=None):
    items = list(reversed(cargar_bandeja().get("items") or []))
    cid = (contacto_id or "").strip()
    if cid:
        items = [i for i in items if (i.get("contacto_id") or "") == cid]
    est = (estado or "").strip().lower()
    if est in ("", "todos", "all", "*"):
        pass
    elif est in ("pendiente", "nuevo", "borrador"):
        items = [i for i in items if i.get("estado") in ("nuevo", "borrador", "editado")]
    else:
        items = [i for i in items if i.get("estado") == est]
    return items[:limite]


# ---------- tasas y borrador ----------

def _leer_tasas():
    try:
        txt = open(RATES_F, encoding="utf-8", errors="replace").read()
    except Exception:
        return {"ok": False, "texto": "", "fecha": "", "vencidas": True, "aviso": "No hay archivo de tasas del día."}
    fecha = ""
    m = re.search(r"(20\d{2}-\d{2}-\d{2})", txt)
    if m:
        fecha = m.group(1)
    vencidas = True
    aviso = "No puedo confirmar una tasa oficial de hoy."
    if fecha:
        try:
            t = time.mktime(time.strptime(fecha, "%Y-%m-%d"))
            edad_h = (_ahora() - t) / 3600.0
            if edad_h <= 36:
                vencidas = False
                aviso = "Tasas con fuente del día %s." % fecha
            else:
                vencidas = True
                aviso = (
                    "La última nota de cotizaciones es del %s y puede estar desactualizada. "
                    "Son referencias de mercado, no tasas fijas de PLUTVS. "
                    "Hay que confirmar el valor del día antes de cualquier operación."
                ) % fecha
        except Exception:
            pass
    # no copiar más de lo necesario
    return {"ok": True, "texto": txt.strip()[:1200], "fecha": fecha, "vencidas": vencidas, "aviso": aviso}


def _normas_txt():
    try:
        t = open(NORMAS_F, encoding="utf-8", errors="replace").read()
        return t.strip()[:2500]
    except Exception:
        return (
            "Eres el agente de atención de PLUTVS BANK (GF&ERROR ENTERPRISE), remesas BRL↔Cuba. "
            "Nunca pidas claves, contraseñas ni códigos. Nunca muevas dinero. "
            "Advierte posibles estafas. No prometas tasas sin la fuente del día. "
            "Esto es un BORRADOR: no se envía solo."
        )


def _finanzas_corta():
    try:
        t = open(FINANZAS_F, encoding="utf-8", errors="replace").read()
        return t.strip()[:800]
    except Exception:
        return ""


def _mem_libre_mb():
    try:
        for line in open("/proc/meminfo"):
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    except Exception:
        return 0
    return 0


def _modelo_vivo():
    try:
        r = urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=2)
        return r.status == 200
    except Exception:
        return False


def _draft_plantilla(item, tasas):
    nombre = item.get("nombre") or "cliente"
    texto = (item.get("texto") or "").strip()
    tipo = item.get("tipo") or "texto"
    if tipo != "texto":
        cuerpo_in = "He recibido un %s." % tipo
        if texto and not texto.startswith("["):
            cuerpo_in += " Nota: «%s»." % texto[:280]
    else:
        cuerpo_in = "He recibido su mensaje: «%s»." % (texto[:280] or "…")
    aviso = tasas.get("aviso") or ""
    return (
        "Hola, gracias por escribirnos. Soy el asistente de atención de PLUTVS BANK "
        "(GF&ERROR ENTERPRISE).\n\n"
        "%s\n\n"
        "%s\n\n"
        "No le pediré claves ni códigos, y no moveré dinero desde este chat. "
        "Si alguien se presenta como PLUTVS y le pide contraseñas, códigos o una transferencia urgente, "
        "no los envíe y avíseme.\n\n"
        "¿En qué puedo ayudarle: una cotización, el estado de un envío, u otra consulta?"
    ) % (cuerpo_in, aviso)


_PIDE_SECRETO = re.compile(r"(?i)(env[ií]e|m[aá]nde|p[aá]se|comparta|d[ií]game|escriba|ind[ií]que|necesito|proporcione)[^.\n]{0,40}(contrase[ñn]a|clave|c[oó]digo|pin|token|cvv|n[uú]mero de (la )?tarjeta)")
_MUEVE_DINERO = re.compile(r"(?i)(ya (le )?(transfer[ií]|envi[eé]|deposit[eé])|he (transferido|enviado el dinero|depositado)|realic[eé] (la|el) (transferencia|env[ií]o|pago))")


def _borrador_seguro(out, tasas):
    """Revisa el borrador del modelo. Si rompe una norma, se usa la plantilla."""
    t = (out or "").strip()
    if len(t) < 40:
        return False, "vacío o muy corto"
    if len(t) > 1800:
        return False, "muy largo"
    if _PIDE_SECRETO.search(t):
        return False, "pide claves o códigos"
    if _MUEVE_DINERO.search(t):
        return False, "dice que movió dinero"
    if tasas.get("vencidas", True):
        # sin fuente del día: no puede dar valores de cambio
        if re.search(r"(?i)(R\$|USD|BRL|CUP|MLC|EUR|tasa|cambio|cotizaci)[^\n]{0,25}\d+[.,]?\d*", t):
            return False, "da una tasa sin fuente del día"
    return True, "ok"


def _borrador_nube(prompt_sys, user):
    import sys as _sysm
    _sysm.path.insert(0, BIN)
    import colmena as C
    k = C.load_keys()
    if k.get("GEMINI_API_KEY") and C.cool_ok("Gemini"):
        try:
            return C.try_models(C.gemini_models(k["GEMINI_API_KEY"]),
                                lambda m: C.ask_gemini(k["GEMINI_API_KEY"], m, user, prompt_sys))[0]
        except Exception:
            pass
    if k.get("GROQ_API_KEY"):
        return C.try_models(C.groq_models(k["GROQ_API_KEY"]),
                            lambda m: C.ask_openai(C.GROQ_URL, k["GROQ_API_KEY"], m, user, prompt_sys, max_tokens=500))[0]
    return ""



def _borrador_aceptable(txt):
    t = (txt or "").strip()
    if len(t) < 80:
        return False
    low = t.lower()
    malas = (
        "no lo envío", "no lo envio", "esto es un borrador", "redacta un borrador",
        "no invento datos", "no me hace a fitogf", "el ok de fitogf",
    )
    if any(m in low for m in malas):
        return False
    buenas = ("hola", "gracias", "plutvs", "cotiz", "tasa", "ayuda", "escribirnos", "usted", "les confirmo")
    return any(b in low for b in buenas)

def generar_borrador(item):
    tasas = _leer_tasas()
    prompt_sys = _normas_txt()
    extra = _finanzas_corta()
    user = (
        "Redacta un BORRADOR breve (8 a 14 líneas como máximo) de respuesta al cliente. "
        "No lo envíes. No inventes datos. Si las tasas no son del día, dilo con claridad y no prometas un valor.\n\n"
        "Contacto: %s (categoría: %s)\n"
        "Canal: %s\n"
        "Tipo de mensaje: %s\n"
        "Mensaje:\n%s\n\n"
        "Tasas / fuente:\n%s\nAviso: %s\n"
    ) % (
        item.get("nombre") or "",
        item.get("categoria") or "",
        item.get("canal") or "",
        item.get("tipo") or "texto",
        (item.get("texto") or "")[:800],
        tasas.get("texto") or "(sin archivo)",
        tasas.get("aviso") or "",
    )
    if extra:
        user += "\nNotas internas (no las copies enteras):\n" + extra
    fuente = "plantilla"
    texto = _draft_plantilla(item, tasas)
    messages = [
        {"role": "system", "content": prompt_sys},
        {"role": "user", "content": user},
    ]
    intentos = []
    # 1) modelo local solo si ya está en marcha (tope corto). Si responde mal, plantilla.
    if _modelo_vivo():
        try:
            import sys as _sysm
            _sysm.path.insert(0, BIN)
            import local_llm
            out, _dt = local_llm.chat(messages, maxt=220, temp=0.2, to=15)
            ok, motivo = _borrador_seguro(out, tasas)
            if ok and _borrador_aceptable(out):
                texto, fuente = out.strip(), "local"
            else:
                intentos.append("local: " + (motivo if not ok else "no parece respuesta al cliente"))
        except Exception as e:
            intentos.append("local: " + type(e).__name__)
    else:
        intentos.append("local: no está en marcha")
    # 2) no se llama a la nube en cada mensaje (gasta el cupo). Queda la plantilla segura.
    return {
        "borrador": texto.strip(),
        "borrador_fuente": fuente,
        "aviso_tasas": tasas.get("aviso") or "",
        "tasas_vencidas": bool(tasas.get("vencidas", True)),
        "borrador_intentos": intentos,
    }


# ---------- notificaciones ----------

def _preview(texto, n=140):
    t = re.sub(r"\s+", " ", (texto or "").strip())
    if len(t) > n:
        return t[: n - 1] + "…"
    return t


def _abrir_app_cmd():
    # Preferir la app Waix si está instalada; si no, la página de la bandeja.
    return (
        "am start -a android.intent.action.VIEW "
        "-d http://127.0.0.1:8787/mensajes.html "
        ">/dev/null 2>&1 || true"
    )


def notificar_fito(item):
    if item.get("categoria") in SILENCIO:
        return {"ok": True, "silencio": True}
    canal = "WhatsApp" if item.get("canal") == "whatsapp" else "Telegram"
    nombre = item.get("nombre") or "alguien"
    cat = item.get("categoria") or "desconocido"
    tipo = item.get("tipo") or "texto"
    if tipo != "texto":
        cuerpo = "%s le envió un %s." % (nombre, tipo)
        if item.get("texto") and not str(item.get("texto")).startswith("["):
            cuerpo += " " + _preview(item.get("texto"), 80)
    else:
        cuerpo = "%s le escribió: %s" % (nombre, _preview(item.get("texto")) or "(sin texto)")
    titulo = "Waix · %s (%s)" % (canal, cat)
    texto_av = "%s (%s) por %s. %s" % (nombre, cat, canal, cuerpo)
    # ntfy + notify.jsonl (la app ya sabe leer /api/notify; Telegram reenvía tipo alerta)
    try:
        import sys as _sysm
        _sysm.path.insert(0, BIN)
        from notify import notificar
        notificar(texto_av, "alerta", url="http://127.0.0.1:8787/mensajes.html")
    except Exception:
        try:
            p = os.path.join(DIR, "notify.jsonl")
            rec = {"t": _ahora(), "texto": texto_av, "tipo": "alerta", "url": "http://127.0.0.1:8787/mensajes.html"}
            with open(p, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            _chmod600(p)
        except Exception:
            pass
    # notificación nativa de Android vía Termux
    try:
        nid = 8708 + (sum(ord(ch) for ch in (item.get("id") or "x")) % 40)
        cmd = [
            "termux-notification",
            "--id", str(nid),
            "--title", titulo,
            "--content", cuerpo[:200],
            "--priority", "high",
            "--led-color", "FF8800",
            "--button1", "Abrir bandeja",
            "--button1-action", _abrir_app_cmd(),
            "--action", _abrir_app_cmd(),
        ]
        subprocess.run(cmd, timeout=8, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass
    return {"ok": True}


# ---------- registro ----------

def _tipo_desde(tipo_msg, texto=""):
    t = (tipo_msg or "").lower() or "texto"
    mapa = {
        "text": "texto",
        "texto": "texto",
        "image": "imagen",
        "imagen": "imagen",
        "photo": "imagen",
        "audio": "audio",
        "voice": "audio",
        "video": "video",
        "video_note": "video",
        "sticker": "sticker",
        "document": "documento",
        "documento": "documento",
        "location": "ubicación",
        "ubicacion": "ubicación",
        "contacts": "contacto",
        "animation": "animacion",
        "button": "texto",
        "interactive": "texto",
        "unsupported": "mensaje de un tipo que WhatsApp no deja leer (encuesta, mensaje temporal o similar)",
        "reaction": "reacción",
        "contacto": "contacto",
    }
    if t in mapa:
        return mapa[t]
    if texto.startswith("[") and texto.endswith("]") and len(texto) < 40:
        return texto.strip("[]") or "otro"
    return t or "otro"


def _ventana(ts):
    try:
        ts = float(ts or 0)
    except Exception:
        ts = 0
    if ts > 10_000_000_000:  # milisegundos
        ts = ts / 1000.0
    if ts <= 0:
        ts = _ahora()
    hasta = ts + VENTANA_S
    return ts, hasta, (_ahora() <= hasta)


def registrar(canal, from_id, nombre="", texto="", tipo="texto", ts=None, raw_id="", clave_kv=""):
    canal = "telegram" if canal == "telegram" else "whatsapp"
    from_id = str(from_id or "").strip()
    if not from_id:
        return {"ok": False, "error": "sin remitente"}
    keys = [k for k in (clave_kv, raw_id, "%s:%s:%s:%s" % (canal, from_id, ts or "", (texto or "")[:80])) if k]
    if any(_ya_visto(k) for k in keys):
        return {"ok": True, "duplicado": True, "detener_auto": False}
    for it in cargar_bandeja().get("items") or []:
        if raw_id and it.get("raw_id") == raw_id:
            return {"ok": True, "duplicado": True, "id": it.get("id"), "detener_auto": it.get("categoria") in DETENER_AUTO}
        if clave_kv and it.get("clave_kv") == clave_kv:
            return {"ok": True, "duplicado": True, "id": it.get("id"), "detener_auto": it.get("categoria") in DETENER_AUTO}
    dedup = keys[0]
    c = find_or_create(canal, from_id, nombre)
    ts_in, hasta, dentro = _ventana(ts)
    tipo = _tipo_desde(tipo, texto)
    item = {
        "id": _nid(),
        "canal": canal,
        "contacto_id": c.get("id"),
        "nombre": c.get("nombre") or nombre or from_id,
        "categoria": c.get("categoria") or "desconocido",
        "from_id": from_id,
        "texto": texto or ("" if tipo == "texto" else "[%s]" % tipo),
        "tipo": tipo,
        "ts": ts_in,
        "recibido": _iso(ts_in),
        "ventana_hasta": hasta,
        "ventana_24h": dentro if canal == "whatsapp" else True,
        "estado": "nuevo",
        "borrador": "",
        "borrador_fuente": "",
        "aviso_tasas": "",
        "aviso_ventana": (
            "" if (canal != "whatsapp" or dentro)
            else "Pasaron más de 24 horas desde este mensaje. En WhatsApp, fuera de esa ventana solo se puede usar una plantilla aprobada."
        ),
        "raw_id": raw_id or "",
        "clave_kv": clave_kv or "",
    }
    if item["categoria"] in CON_BORRADOR:
        d = generar_borrador(item)
        item.update(d)
        item["estado"] = "borrador"
    lock = _lock_path(BANDEJA)
    try:
        b = cargar_bandeja()
        b.setdefault("items", []).append(item)
        if len(b["items"]) > 500:
            b["items"] = b["items"][-400:]
        guardar_bandeja(b)
    finally:
        lock.close()
    for k in keys:
        _marcar_visto(k)
    notificar_fito(item)
    return {
        "ok": True,
        "id": item["id"],
        "categoria": item["categoria"],
        "detener_auto": item["categoria"] in DETENER_AUTO,
        "item": item,
    }


def registrar_telegram(uid, nombre, texto, tipo="texto", ts=None, raw_id=""):
    return registrar("telegram", str(uid), nombre, texto, tipo, ts=ts, raw_id=str(raw_id or ""))


# ---------- WhatsApp sondeo ----------

def _entrada_conf():
    conf = _load_json(H("~/.waix/wa_business.json"), {})
    url = (conf.get("entrada_url") or "").rstrip("/")
    clave = ""
    try:
        clave = open(H("~/.waix/wa_entrada_clave"), encoding="utf-8").read().strip()
    except Exception:
        clave = ""
    return url, clave


def _leer_entrada(marcar_keys=None, borrar=None):
    url, clave = _entrada_conf()
    if not url or not clave:
        return {"ok": False, "error": "falta url o clave de recepción", "nuevos": []}
    # nunca imprimir la clave
    body = None
    q = "/leer"
    if borrar:
        body = json.dumps({"borrar": borrar}).encode()
    elif marcar_keys:
        body = json.dumps({"marcar": list(marcar_keys)}).encode()
    req = urllib.request.Request(
        url + q,
        data=body,
        headers={
            "Authorization": "Bearer " + clave,
            "User-Agent": "waix-vigilante",
            "Content-Type": "application/json",
        },
        method="POST" if body else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            raw = r.read().decode("utf-8", "replace")
            code = r.getcode()
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace") if e.fp else ""
        code = e.code
    except Exception as e:
        return {"ok": False, "error": type(e).__name__, "nuevos": []}
    try:
        d = json.loads(raw) if raw else {}
    except ValueError:
        return {"ok": False, "error": "respuesta ilegible", "nuevos": []}
    if code >= 400 or d.get("error"):
        return {"ok": False, "error": "http", "nuevos": []}
    d["ok"] = True
    return d


def procesar_whatsapp(marcar=True):
    d = _leer_entrada()
    if not d.get("ok"):
        return {"ok": False, "error": d.get("error") or "leer", "procesados": 0}
    hechos = []
    keys = []
    for m in d.get("nuevos") or []:
        if (m.get("tipo") or "mensaje") not in ("mensaje", "prueba"):
            continue
        de = _norm_wa(m.get("de") or "")
        if not de:
            continue
        clave = m.get("clave_kv") or m.get("id") or ""
        r = registrar(
            "whatsapp",
            de,
            m.get("nombre") or "",
            m.get("texto") or "",
            m.get("tipo_msg") or "text",
            ts=m.get("ts"),
            raw_id=m.get("id") or "",
            clave_kv=clave,
        )
        if r.get("ok"):
            hechos.append(r)
            if clave:
                keys.append(clave)
    if marcar and keys:
        _leer_entrada(marcar_keys=keys)
    return {"ok": True, "procesados": len(hechos), "items": [h.get("id") for h in hechos]}


def borrar_entrada(claves):
    claves = [k for k in (claves or []) if isinstance(k, str) and k[:2] in ("m:", "r:")]
    if not claves:
        return {"ok": False, "error": "sin claves"}
    d = _leer_entrada(borrar=claves)
    return {"ok": "borrados" in d or d.get("ok"), "borrados": d.get("borrados", 0)}


# ---------- aprobar / editar / descartar ----------

def editar(mid, texto):
    texto = (texto or "").strip()
    if not texto:
        return {"ok": False, "error": "falta el texto"}
    lock = _lock_path(BANDEJA)
    try:
        b = cargar_bandeja()
        it = None
        for x in b.get("items") or []:
            if x.get("id") == mid:
                it = x
                break
        if not it:
            return {"ok": False, "error": "no encuentro ese mensaje"}
        it["borrador"] = texto
        it["borrador_fuente"] = "editado"
        it["estado"] = "editado"
        guardar_bandeja(b)
        return {"ok": True, "item": it}
    finally:
        lock.close()


def descartar(mid):
    lock = _lock_path(BANDEJA)
    try:
        b = cargar_bandeja()
        it = None
        for x in b.get("items") or []:
            if x.get("id") == mid:
                it = x
                break
        if not it:
            return {"ok": False, "error": "no encuentro ese mensaje"}
        it["estado"] = "descartado"
        guardar_bandeja(b)
        return {"ok": True, "item": it}
    finally:
        lock.close()


def _enviar_whatsapp(numero, texto):
    import sys as _sysm
    cmd = [_sysm.executable, os.path.join(BIN, "wa_business.py"), "enviar", numero, texto, "--confirmar"]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    out = ((p.stdout or "") + "\n" + (p.stderr or "")).strip()
    ok = p.returncode == 0 and "enviado" in out.lower()
    return ok, out[:400]


def _enviar_telegram(chat_id, texto):
    import sys as _sysm
    _sysm.path.insert(0, BIN)
    import telegram
    c = telegram.load_cfg()
    if not c.get("token"):
        return False, "bot de Telegram no configurado"
    telegram.send_text(c, texto, chat=int(chat_id))
    return True, "enviado"


def aprobar(mid, confirmar=False, texto=None):
    if not confirmar:
        return {
            "ok": False,
            "error": "necesita el OK de FitoGF",
            "hint": "En la app pulse Aprobar, o: python ~/waix/bin/agente_mensajes.py aprobar %s --confirmar" % mid,
        }
    lock = _lock_path(BANDEJA)
    try:
        b = cargar_bandeja()
        it = None
        for x in b.get("items") or []:
            if x.get("id") == mid:
                it = x
                break
        if not it:
            return {"ok": False, "error": "no encuentro ese mensaje"}
        if it.get("estado") == "enviado":
            return {"ok": False, "error": "ya estaba enviado"}
        if it.get("estado") == "descartado":
            return {"ok": False, "error": "está descartado"}
        cuerpo = (texto or it.get("borrador") or "").strip()
        if not cuerpo:
            return {"ok": False, "error": "no hay borrador que enviar"}
        if it.get("canal") == "whatsapp":
            ts_in, hasta, dentro = _ventana(it.get("ts"))
            it["ventana_24h"] = dentro
            it["ventana_hasta"] = hasta
            if not dentro:
                it["aviso_ventana"] = (
                    "Pasaron más de 24 horas desde el último mensaje de esta persona. "
                    "WhatsApp solo permite una plantilla aprobada (ahora mismo solo está hello_world). "
                    "No envié el texto libre."
                )
                guardar_bandeja(b)
                return {"ok": False, "razon": "ventana_24h", "error": it["aviso_ventana"], "item": it}
        # enviar fuera del lock lo más breve posible: soltamos, enviamos, volvemos
        canal = it.get("canal")
        dest = it.get("from_id")
        guardar_bandeja(b)
    finally:
        lock.close()
    try:
        if canal == "whatsapp":
            ok, out = _enviar_whatsapp(_norm_wa(dest), cuerpo)
        else:
            ok, out = _enviar_telegram(dest, cuerpo)
    except Exception as e:
        ok, out = False, type(e).__name__
    lock = _lock_path(BANDEJA)
    try:
        b = cargar_bandeja()
        it = None
        for x in b.get("items") or []:
            if x.get("id") == mid:
                it = x
                break
        if not it:
            return {"ok": False, "error": "se envió o falló, pero ya no hallo el ítem"}
        if texto:
            it["borrador"] = cuerpo
        it["envio_log"] = out
        if ok:
            it["estado"] = "enviado"
            it["enviado_en"] = _iso()
        else:
            it["estado"] = it.get("estado") or "borrador"
            it["aviso_envio"] = "No se pudo enviar: " + (out or "error")
        guardar_bandeja(b)
        return {"ok": ok, "item": it, "detalle": out}
    finally:
        lock.close()


# ---------- comandos desde el chat de Waix (app) ----------

_CATS_RE = r"(cliente conocido|cliente|familiar|familia|amigo|amiga|spam|desconocido)"


def _ident_kw(ident):
    ident = (ident or "").strip()
    if ident.startswith("c-"):
        return {"cid": ident}
    if ident.startswith("m-"):
        it = item_por_id(ident)
        return {"cid": (it or {}).get("contacto_id")} if it else {}
    if ident.lower().startswith("tg:"):
        return {"telegram": ident[3:]}
    if len(re.sub(r"\D", "", ident)) >= 10:
        return {"whatsapp": ident}
    if ident.isdigit():
        return {"telegram": ident}
    return {}


def comando_chat(texto):
    """Devuelve una respuesta si el texto es un comando de agenda/bandeja; si no, None."""
    t = (texto or "").strip()
    tl = t.lower()
    if re.fullmatch(r"/?agenda( de contactos)?", tl):
        filas = ["%s: %s (WhatsApp %s / Telegram %s)" % (
            c.get("nombre"), c.get("categoria"),
            ",".join(c.get("whatsapp") or []) or "-", ",".join(c.get("telegram") or []) or "-")
            for c in listar_agenda()]
        return "Agenda:\n" + ("\n".join(filas) or "vacía")
    if re.fullmatch(r"/?(bandeja|mensajes)( pendientes)?", tl):
        its = listar_bandeja(estado="pendiente")
        if not its:
            return "No hay mensajes pendientes."
        filas = ["%s · %s · %s (%s): %s" % (i.get("id"), "WhatsApp" if i.get("canal") == "whatsapp" else "Telegram",
                 i.get("nombre"), i.get("categoria"), _preview(i.get("texto"), 80)) for i in its[:15]]
        return "Pendientes:\n" + "\n".join(filas) + "\n\nPara responder: abra Mensajes, o escriba «ver ID», «aprobar ID», «editar ID texto» o «descartar ID»."
    m = re.fullmatch(r"/?(?:clasifica|clasificar|marca|marcar|pon|poner|guarda|guardar|agrega|agregar)\s+(\S+)\s+(?:como\s+)?" + _CATS_RE + r"(?:\s+(.+))?", t, flags=re.I)
    if not m:
        m2 = re.fullmatch(r"/" + _CATS_RE + r"\s+(\S+)(?:\s+(.+))?", t, flags=re.I)
        if m2:
            m = (m2.group(2), m2.group(1), m2.group(3))
    else:
        m = (m.group(1), m.group(2), m.group(3))
    if m:
        ident, cat, nombre = m
        cat = {"familia": "familiar", "amiga": "amigo", "cliente conocido": "cliente"}.get(cat.lower(), cat.lower())
        kw = _ident_kw(ident)
        if not kw:
            return "No entendí a quién. Use el número con código de país (ej. 55000000000), tg:ID de Telegram o el ID del mensaje."
        r = clasificar(cat, nombre=(nombre or "").strip() or None, **kw)
        if not r.get("ok"):
            return r.get("error") or "No pude clasificarlo."
        c = r["contacto"]
        return "Listo: %s quedó como %s." % (c.get("nombre"), c.get("categoria"))
    m = re.fullmatch(r"/?ver\s+(m-[0-9a-f]{12})", tl)
    if m:
        it = item_por_id(m.group(1))
        if not it:
            return "No encuentro ese mensaje."
        out = "%s (%s) por %s: %s" % (it.get("nombre"), it.get("categoria"), it.get("canal"), it.get("texto") or "")
        if it.get("borrador"):
            out += "\n\nBorrador:\n" + it["borrador"]
        for k in ("aviso_ventana", "aviso_tasas"):
            if it.get(k):
                out += "\n⚠️ " + it[k]
        return out
    m = re.fullmatch(r"/?aprobar\s+(m-[0-9a-f]{12})", tl)
    if m:
        r = aprobar(m.group(1), confirmar=True)
        return "Enviado." if r.get("ok") else ("No se envió: " + (r.get("error") or r.get("detalle") or "error"))
    m = re.fullmatch(r"/?descartar\s+(m-[0-9a-f]{12})", tl)
    if m:
        r = descartar(m.group(1))
        return "Descartado." if r.get("ok") else (r.get("error") or "error")
    m = re.fullmatch(r"/?editar\s+(m-[0-9a-f]{12})\s+(.+)", t, flags=re.I | re.S)
    if m:
        r = editar(m.group(1).lower(), m.group(2))
        return ("Borrador cambiado. Para enviarlo escriba «aprobar %s»." % m.group(1).lower()) if r.get("ok") else (r.get("error") or "error")
    return None


# ---------- API HTTP (waix-api) ----------

def api_get(path):
    u = path.split("?", 1)
    p = u[0]
    qs = {}
    if len(u) > 1:
        for part in u[1].split("&"):
            if "=" in part:
                k, v = part.split("=", 1)
                qs[k] = urllib.parse.unquote(v)
    if p.startswith("/api/agenda"):
        return {"ok": True, "contactos": listar_agenda()}
    estado = qs.get("estado")
    cid = qs.get("contacto_id") or qs.get("cid") or ""
    try:
        lim = int(qs.get("limite") or qs.get("limit") or 80)
    except Exception:
        lim = 80
    return {"ok": True, "items": listar_bandeja(estado=estado, limite=lim, contacto_id=cid or None)}


def api_post(path, body):
    body = body or {}
    if path.startswith("/api/agenda"):
        r = clasificar(
            body.get("categoria"),
            whatsapp=body.get("whatsapp") or body.get("de"),
            telegram=body.get("telegram"),
            cid=body.get("id") or body.get("contacto_id"),
            nombre=body.get("nombre"),
            notas=body.get("notas"),
        )
        return r
    mid = body.get("id") or body.get("mensaje_id")
    if path.rstrip("/").endswith("/aprobar"):
        return aprobar(mid, confirmar=bool(body.get("confirmar")), texto=body.get("texto"))
    if path.rstrip("/").endswith("/descartar"):
        return descartar(mid)
    if path.rstrip("/").endswith("/editar"):
        return editar(mid, body.get("texto") or "")
    if path.rstrip("/").endswith("/borrar-prueba"):
        # solo para limpieza de pruebas con wa_id conocido
        return {"ok": False, "error": "use el comando de prueba"}
    return {"ok": False, "error": "ruta no válida"}


# ---------- CLI ----------

def _print_contacto(c):
    print("- %s | %s | wa:%s tg:%s | %s" % (
        c.get("nombre") or "?",
        c.get("categoria") or "?",
        ",".join(c.get("whatsapp") or []) or "—",
        ",".join(c.get("telegram") or []) or "—",
        c.get("id"),
    ))


def _print_item(it, largo=False):
    print("- %s [%s] %s %s (%s) %s" % (
        it.get("id"), it.get("estado"), it.get("canal"), it.get("nombre"),
        it.get("categoria"), it.get("tipo"),
    ))
    if it.get("texto"):
        print("  msg: %s" % _preview(it.get("texto"), 200))
    if largo and it.get("borrador"):
        print("  borrador (%s):\n%s" % (it.get("borrador_fuente") or "?", it["borrador"]))
    if it.get("aviso_ventana"):
        print("  aviso: %s" % it["aviso_ventana"])
    if it.get("aviso_tasas"):
        print("  tasas: %s" % it["aviso_tasas"])


def main(argv):
    asegurar_semilla()
    if len(argv) < 2 or argv[1] in ("-h", "--help", "ayuda"):
        print(__doc__.strip())
        print(
            "Uso:\n"
            "  agenda | listar-agenda\n"
            "  categoria <numero|id|tg> <cliente|desconocido|familiar|amigo|spam> [nombre]\n"
            "  agregar --nombre N --whatsapp W|--telegram T [--categoria C] [--notas ...]\n"
            "  bandeja [pendiente|enviado|descartado]\n"
            "  procesar_whatsapp [--no-marcar]\n"
            "  aprobar <id> --confirmar\n"
            "  editar <id> <texto>\n"
            "  descartar <id>\n"
            "  ver <id>"
        )
        return 0
    cmd = argv[1].lower()
    rest = argv[2:]
    if cmd in ("agenda", "listar-agenda", "listar_agenda"):
        for c in listar_agenda():
            _print_contacto(c)
        return 0
    if cmd in ("categoria", "clasificar"):
        if len(rest) < 2:
            raise SystemExit("Uso: categoria <numero|id|tg> <categoria> [nombre]")
        ident, cat = rest[0], rest[1]
        nombre = " ".join(rest[2:]).strip() or None
        kw = {}
        if ident.startswith("c-"):
            kw["cid"] = ident
        elif ident.startswith("m-"):
            it = item_por_id(ident)
            if not it:
                raise SystemExit("no encuentro ese mensaje")
            kw["cid"] = it.get("contacto_id")
        elif len(re.sub(r"\D", "", ident)) >= 10:
            kw["whatsapp"] = ident
        else:
            kw["telegram"] = ident
        r = clasificar(cat, nombre=nombre, **kw)
        if not r.get("ok"):
            raise SystemExit(r.get("error") or "error")
        _print_contacto(r["contacto"])
        return 0
    if cmd == "agregar":
        nombre = whatsapp = telegram = notas = None
        cat = "desconocido"
        i = 0
        while i < len(rest):
            if rest[i] == "--nombre" and i + 1 < len(rest):
                nombre = rest[i + 1]; i += 2; continue
            if rest[i] == "--whatsapp" and i + 1 < len(rest):
                whatsapp = rest[i + 1]; i += 2; continue
            if rest[i] == "--telegram" and i + 1 < len(rest):
                telegram = rest[i + 1]; i += 2; continue
            if rest[i] == "--categoria" and i + 1 < len(rest):
                cat = rest[i + 1]; i += 2; continue
            if rest[i] == "--notas" and i + 1 < len(rest):
                notas = rest[i + 1]; i += 2; continue
            i += 1
        if whatsapp:
            find_or_create("whatsapp", whatsapp, nombre or "")
        elif telegram:
            find_or_create("telegram", telegram, nombre or "")
        else:
            raise SystemExit("Indique --whatsapp o --telegram")
        r = clasificar(cat, whatsapp=whatsapp, telegram=telegram, nombre=nombre, notas=notas)
        if not r.get("ok"):
            raise SystemExit(r.get("error") or "error")
        _print_contacto(r["contacto"])
        return 0
    if cmd in ("bandeja", "listar"):
        est = rest[0] if rest else "pendiente"
        for it in listar_bandeja(estado=est):
            _print_item(it, largo=False)
        return 0
    if cmd in ("procesar_whatsapp", "procesar", "sondear"):
        r = procesar_whatsapp(marcar=("--no-marcar" not in rest))
        print("procesados: %s" % r.get("procesados", 0))
        if r.get("error"):
            raise SystemExit(r["error"])
        for mid in r.get("items") or []:
            it = item_por_id(mid)
            if it:
                _print_item(it, largo=True)
        return 0
    if cmd == "ver":
        if not rest:
            raise SystemExit("Uso: ver <id>")
        it = item_por_id(rest[0])
        if not it:
            raise SystemExit("no encuentro ese mensaje")
        _print_item(it, largo=True)
        return 0
    if cmd == "aprobar":
        confirmar = "--confirmar" in rest
        ids = [x for x in rest if not x.startswith("-")]
        if not ids:
            raise SystemExit("Uso: aprobar <id> --confirmar")
        r = aprobar(ids[0], confirmar=confirmar)
        if not r.get("ok"):
            raise SystemExit(r.get("error") or "no enviado")
        print("Enviado.")
        return 0
    if cmd == "editar":
        if len(rest) < 2:
            raise SystemExit("Uso: editar <id> <texto>")
        r = editar(rest[0], " ".join(rest[1:]))
        if not r.get("ok"):
            raise SystemExit(r.get("error") or "error")
        print("Borrador actualizado.")
        return 0
    if cmd == "descartar":
        if not rest:
            raise SystemExit("Uso: descartar <id>")
        r = descartar(rest[0])
        if not r.get("ok"):
            raise SystemExit(r.get("error") or "error")
        print("Descartado.")
        return 0
    raise SystemExit("Comando no conocido. Use ayuda.")


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv) or 0)
    except SystemExit:
        raise
    except Exception as e:
        sys.exit("Error: %s" % type(e).__name__)
