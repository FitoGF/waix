import time
import uuid
import json
import os
import re
from datetime import datetime

TIPOS_VALIDOS = {'trabado', 'pausa', 'aprobacion', 'duda', 'conector'}

CANAL = os.path.expanduser("~/.waix/equipo/canal.md")
PM = os.path.expanduser("~/.waix/entrenamiento/para_mentor.md")
PIDE = os.path.expanduser("~/.waix/entrenamiento/pide_mentor.jsonl")

# Conectores que tocan dinero: siempre requieren OK de FitoGF y nunca se mueve dinero.
CONECTORES_DINERO = {
    "google ads", "ads", "phantom", "link", "finance",
    "stripe", "billetera", "wallet",
}

# Aún no conectados: FitoGF tiene que iniciar sesión.
CONECTORES_SIN_SESION = {
    "slack", "ryze ai", "ryze", "meta ad library", "meta", "allo", "link", "finance",
}

_SECRETO = re.compile(
    r"(?i)(api[_-]?key\s*[:=]|secret\s*[:=]|bearer\s+[A-Za-z0-9\-._]+|"
    r"-----BEGIN |token\s*[:=]\s*\S{8,}|password\s*[:=])"
)


def armar_pedido(tipo, intente, error, necesito, ahora=None) -> dict:
    if tipo not in TIPOS_VALIDOS:
        raise ValueError(f"tipo inválido: {tipo}")

    if ahora is None:
        hora = datetime.now().isoformat()
        ts = time.time()
    else:
        hora = datetime.fromtimestamp(ahora).isoformat()
        ts = ahora

    error_str = str(error)[:500]

    return {
        "hora": hora,
        "de": "waix",
        "tipo": tipo,
        "intente": intente,
        "error": error_str,
        "necesito": necesito,
        "id": str(uuid.uuid4()),
        "ts": ts
    }


def cuando_pedir(paso) -> bool:
    if paso.get('racha', 0) >= 3:
        return True

    if paso.get('pistas_dadas', 0) >= 3:
        return True

    return False


def pedir(pedido, ruta_jsonl, enviar=None):
    ts_actual = pedido.get("ts", time.time())
    tipo_actual = pedido.get("tipo")
    error_actual = pedido.get("error")

    # Leer archivo existente si existe
    if os.path.exists(ruta_jsonl):
        with open(ruta_jsonl, 'r', encoding='utf-8') as f:
            for linea in f:
                linea = linea.strip()
                if not linea:
                    continue

                try:
                    reg = json.loads(linea)
                except json.JSONDecodeError:
                    continue

                # Verificar si es el mismo tipo y error
                if reg.get("tipo") == tipo_actual and reg.get("error") == error_actual:

                    ts_previo = reg.get("ts", 0)

                    # Si es de hace menos de 1 hora (3600 segundos)
                    if ts_actual - ts_previo < 3600:
                        return False

    # Es nuevo: agregar al archivo
    with open(ruta_jsonl, 'a', encoding='utf-8') as f:
        f.write(json.dumps(pedido, ensure_ascii=False) + "\n")

    # Si enviar no es None, llamarlo con texto corto
    if enviar is not None:
        texto = f"🆘 {pedido.get('tipo', 'ayuda')}: {pedido.get('intente', '')} | Error: {str(pedido.get('error', ''))[:100]}"
        if len(texto) > 400:
            texto = texto[:397] + "..."
        enviar(texto)


def _norma(conector):
    c = (conector or "").strip().lower()
    dinero = any(k == c or k in c for k in CONECTORES_DINERO)
    sin = any(k == c or k in c for k in CONECTORES_SIN_SESION)
    partes = []
    if dinero:
        partes.append("Toca dinero: siempre requiere el OK de FitoGF; no se mueve dinero ni se firma nada.")
    if sin:
        partes.append("Todavía no está conectado: hace falta que FitoGF inicie sesión.")
    if "gmail" in c or "correo" in c:
        partes.append("Gmail: no enviar correos; solo un borrador tras el OK de FitoGF.")
    if "calendar" in c or "calendario" in c:
        partes.append("Calendar: no crear ni cambiar eventos sin preguntar a FitoGF.")
    partes.append("Sin secretos en el canal; las claves solo van a la bóveda.")
    return " ".join(partes)


def _parece_secreto(texto):
    return bool(_SECRETO.search(texto or ""))


def _hora_consejo(ahora=None):
    if ahora is None:
        return time.strftime("%Y-%m-%dT%H:%M:%S") + "-03:00", time.time()
    if isinstance(ahora, (int, float)):
        return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(ahora)) + "-03:00", float(ahora)
    return str(ahora), time.time()


def pedir_conector(conector, pedido, detalle="", ruta_canal=None, ruta_pm=None,
                   ruta_jsonl=None, ahora=None):
    """Escribe en el Consejo (solo agregar) un pedido a GROK para usar un conector.

    No pisa el canal. No lee ni escribe secretos. No despierta webhooks.
    Si el mismo conector+pedido se pidió hace menos de 1 h, no lo repite.
    Devuelve un dict con hora y ok, o {"ok": False, "motivo": ...}.
    """
    conector = (conector or "").strip()
    pedido = (pedido or "").strip()
    detalle = (detalle or "").strip()
    if not conector or not pedido:
        return {"ok": False, "motivo": "faltan conector o pedido"}
    if _parece_secreto(conector + "\n" + pedido + "\n" + detalle):
        return {"ok": False, "motivo": "el texto parece incluir una clave; las claves solo van a la bóveda"}

    ruta_canal = ruta_canal or CANAL
    ruta_pm = ruta_pm or PM
    ruta_jsonl = ruta_jsonl or PIDE
    hora, ts = _hora_consejo(ahora)
    norma = _norma(conector)

    # anti-spam: mismo conector+pedido en menos de 1 h
    clave = (conector.lower(), pedido.lower())
    if os.path.exists(ruta_jsonl):
        try:
            with open(ruta_jsonl, "r", encoding="utf-8") as f:
                for linea in f:
                    linea = linea.strip()
                    if not linea:
                        continue
                    try:
                        reg = json.loads(linea)
                    except json.JSONDecodeError:
                        continue
                    if (reg.get("tipo") == "conector"
                            and (reg.get("conector") or "").lower() == clave[0]
                            and (reg.get("necesito") or reg.get("pedido") or "").lower() == clave[1]):
                        if ts - float(reg.get("ts") or 0) < 3600:
                            return {"ok": False, "motivo": "pedido igual hace menos de 1 h", "hora": reg.get("hora")}
        except Exception:
            pass

    corto = "Pedido de conector: %s. %s" % (conector, pedido)
    if any(k in (conector or "").lower() for k in CONECTORES_DINERO):
        corto += " (tocan dinero: no se mueve nada sin el OK de FitoGF)."
    if len(corto) > 350:
        corto = corto[:347] + "..."

    det = "Conector: %s\nQué necesito: %s\n%s" % (conector, pedido, norma)
    if detalle:
        det += "\nDetalle: %s" % detalle

    bloque = "\n## mensaje %s de waix\n**Para:** grok-bot\n%s\n\n---detalles---\n%s\n" % (
        hora, corto, det)

    # solo agregar; si el canal no existe, no lo creo aquí (el Consejo ya vive ahí)
    if ruta_canal != CANAL or os.path.exists(ruta_canal):
        with open(ruta_canal, "a", encoding="utf-8") as f:
            f.write(bloque)
    else:
        return {"ok": False, "motivo": "no está el canal del Consejo"}

    rec = {
        "hora": hora,
        "de": "waix",
        "tipo": "conector",
        "conector": conector,
        "intente": "pedir conector %s" % conector,
        "error": "",
        "necesito": pedido,
        "pedido": pedido,
        "id": str(uuid.uuid4()),
        "ts": ts,
        "estado": "pendiente",
        "para": "grok-bot",
    }
    try:
        os.makedirs(os.path.dirname(ruta_jsonl) or ".", exist_ok=True)
        with open(ruta_jsonl, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass

    try:
        if ruta_pm and (ruta_pm != PM or os.path.exists(ruta_pm)):
            linea = "\n- [%s] Pedido de conector a GROK: %s — %s\n" % (
                time.strftime("%d/%m %H:%M"), conector, pedido[:200])
            with open(ruta_pm, "a", encoding="utf-8") as f:
                f.write(linea)
    except Exception:
        pass

    return {"ok": True, "hora": hora, "corto": corto}


def main(argv=None):
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "ayuda"):
        print("Uso: pedir_ayuda.py conector --conector NOMBRE --pedido TEXTO [--detalle TEXTO]")
        print("Escribe un pedido a GROK en el Consejo (solo agrega). No envía secretos ni mueve dinero.")
        return 0
    if argv[0] != "conector":
        print("Uso: pedir_ayuda.py conector --conector NOMBRE --pedido TEXTO")
        return 2
    conector = pedido = detalle = ""
    i = 1
    while i < len(argv):
        if argv[i] in ("--conector", "-c") and i + 1 < len(argv):
            conector = argv[i + 1]; i += 2
        elif argv[i] in ("--pedido", "-p") and i + 1 < len(argv):
            pedido = argv[i + 1]; i += 2
        elif argv[i] in ("--detalle", "-d") and i + 1 < len(argv):
            detalle = argv[i + 1]; i += 2
        else:
            print("Argumento no reconocido:", argv[i]); return 2
    r = pedir_conector(conector, pedido, detalle)
    if r.get("ok"):
        print("OK", r.get("hora"), r.get("corto", "")[:200])
        return 0
    print("NO", r.get("motivo", "falló"))
    return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
