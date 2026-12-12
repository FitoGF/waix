#!/usr/bin/env python3
import sys
import os
import time
import json

NOTIFY_FILE = os.path.expanduser("~/.waix/notify.jsonl")


APP = "http://127.0.0.1:8787/"
def destino_de(item):
    """Adónde debe llevar el aviso al tocarlo."""
    import re
    u = str(item.get("url") or ""); tipo = str(item.get("tipo") or "")
    if ":6087" in u:
        return u                                   # pantalla del captcha (puerta fija)
    m = re.search(r"/api/escuchar\?(?:.*&)?n=(\d+)", u)
    if m or tipo == "mentor":
        return APP + "#ir=consejo" + ("&n=" + m.group(1) if m else "")
    m = re.match(r"https?://(?:127\.0\.0\.1|localhost):8787(/[^?#]*)", u)
    if m and m.group(1) != "/" and m.group(1).endswith(".html"):
        return u                                   # p. ej. mensajes.html (WhatsApp)
    return APP + "#ir=chat"

def notificar(texto, tipo='alerta', url=None):
    os.makedirs(os.path.dirname(NOTIFY_FILE), exist_ok=True)
    item = {"t": time.time(), "tipo": tipo, "texto": str(texto), "url": url}
    try:  # 09/12 (pedido de FitoGF 09:28): el aviso lleva a su objetivo (Consejo, chat, captcha)
        _d = destino_de(item)
        if _d: item["destino"] = _d
    except Exception:
        pass
    with open(NOTIFY_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")
    if tipo in ("ayuda", "alerta", "tarea", "mentor"):  # 15/11: mentor = aviso de grok-bot/cursor-waix-1
        _ntfy(item)
    return item

def _ntfy(item):
    """Respaldo: aviso push vía ntfy.sh (gratis) si hay tema configurado."""
    try:
        import urllib.request
        topic = json.load(open(os.path.expanduser("~/.waix/ntfy.json"))).get("topic")
        if not topic: return
        h = {"Title": "Waix · mentores" if item["tipo"] == "mentor" else "Waix", "Tags": "robot", "Priority": "high" if item["tipo"] == "ayuda" else "default"}
        _dest = item.get("destino") or APP
        h["Click"] = _dest   # 09/12: tocar el aviso de ntfy abre el objetivo
        acts = ["view, Abrir destino, " + _dest]
        if item.get("url"): acts.insert(0, ("view, Escuchar, " if item["tipo"] == "mentor" else "view, Abrir página, ") + item["url"])
        h["Actions"] = "; ".join(acts)
        req = urllib.request.Request("https://ntfy.sh/" + topic, data=item["texto"].encode("utf-8"),
                                     headers={k: v.encode("utf-8").decode("latin-1") for k, v in h.items()})
        urllib.request.urlopen(req, timeout=10).read()
    except Exception:
        pass

if __name__ == '__main__':
    if len(sys.argv) > 1:
        txt = sys.argv[1]
        tip = sys.argv[2] if len(sys.argv) > 2 else 'alerta'
        notificar(txt, tip)
