#!/data/data/com.termux/files/usr/bin/python3
"""Simula un mensaje entrante (wa_id falso), verifica bandeja y borra la prueba. No envía nada."""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agente_mensajes as am

WA_PRUEBA = "55000000000"
NOMBRE = "Prueba Waix"
TEXTO = "Hola, quisiera saber la tasa de hoy para enviar reales a Cuba."
WAMID = "wamid.PRUEBA.WAIX.1127"

def payload():
    return {
        "object": "whatsapp_business_account",
        "entry": [{
            "id": "927189413136532",
            "changes": [{
                "field": "messages",
                "value": {
                    "messaging_product": "whatsapp",
                    "metadata": {
                        "display_phone_number": "55000000000",
                        "phone_number_id": "1023841054142776",
                    },
                    "contacts": [{"profile": {"name": NOMBRE}, "wa_id": WA_PRUEBA}],
                    "messages": [{
                        "from": WA_PRUEBA,
                        "id": WAMID,
                        "timestamp": str(int(time.time())),
                        "type": "text",
                        "text": {"body": TEXTO},
                    }],
                },
            }],
        }],
    }

def post_webhook():
    url, _clave = am._entrada_conf()
    if not url:
        raise SystemExit("falta entrada_url")
    data = json.dumps(payload()).encode()
    req = urllib.request.Request(
        url + "/",
        data=data,
        headers={"Content-Type": "application/json", "User-Agent": "waix-prueba"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "replace")
        return r.getcode(), raw

def limpiar(item):
    if item and item.get("clave_kv"):
        am.borrar_entrada([item["clave_kv"]])
    # quitar de bandeja
    lock = am._lock_path(am.BANDEJA)
    try:
        b = am.cargar_bandeja()
        b["items"] = [x for x in (b.get("items") or []) if x.get("from_id") != WA_PRUEBA and x.get("raw_id") != WAMID]
        am.guardar_bandeja(b)
    finally:
        lock.close()
    # quitar contacto de prueba si sigue siendo solo ese wa
    lock = am._lock_path(am.AGENDA)
    try:
        d = am._load_json(am.AGENDA, am.agenda_vacia())
        keep = []
        for c in d.get("contactos") or []:
            was = [am._norm_wa(x) for x in (c.get("whatsapp") or [])]
            if WA_PRUEBA in was and c.get("id") != "c-fitogf":
                if was == [WA_PRUEBA] and not (c.get("telegram") or []):
                    continue  # eliminar
                c["whatsapp"] = [w for w in (c.get("whatsapp") or []) if am._norm_wa(w) != WA_PRUEBA]
            keep.append(c)
        d["contactos"] = keep
        am.guardar_agenda(d)
    finally:
        lock.close()
    # visto
    lock = am._lock_path(am.VISTO)
    try:
        v = am._visto_load()
        ids = [x for x in (v.get("ids") or []) if WAMID not in str(x) and WA_PRUEBA not in str(x)]
        v["ids"] = ids
        am._atomic_write(am.VISTO, v)
    finally:
        lock.close()

    # quitar avisos de la prueba en notify.jsonl
    nf = os.path.expanduser("~/.waix/notify.jsonl")
    if os.path.isfile(nf):
        keep = []
        for line in open(nf, encoding="utf-8"):
            if WA_PRUEBA in line or NOMBRE in line or WAMID in line:
                continue
            if not line.endswith("\n"):
                line = line + "\n"
            keep.append(line)
        open(nf, "w", encoding="utf-8").writelines(keep)

def main():
    solo_limpiar = "--limpiar" in sys.argv
    if solo_limpiar:
        # buscar restos
        for it in am.cargar_bandeja().get("items") or []:
            if it.get("from_id") == WA_PRUEBA or it.get("raw_id") == WAMID:
                limpiar(it)
                print("limpia restos")
                return 0
        limpiar(None)
        print("limpia")
        return 0
    code, raw = post_webhook()
    print("webhook", code, (raw or "")[:80], flush=True)
    r = {"procesados": 0, "items": []}
    for i in range(6):
        time.sleep(2 if i else 1)
        r = am.procesar_whatsapp(marcar=True)
        print("procesar", i+1, r.get("procesados"), r.get("items"), flush=True)
        if r.get("procesados"):
            break
    item = None
    for mid in r.get("items") or []:
        it = am.item_por_id(mid)
        if it and it.get("from_id") == WA_PRUEBA:
            item = it
            break
    if not item:
        # buscar en bandeja
        for it in am.cargar_bandeja().get("items") or []:
            if it.get("from_id") == WA_PRUEBA:
                item = it
                break
    ok = True
    if not item:
        print("FALLO: no quedó en la bandeja")
        ok = False
    else:
        print("id", item["id"])
        print("categoria", item.get("categoria"))
        print("estado", item.get("estado"))
        print("tiene_borrador", bool(item.get("borrador")))
        print("fuente", item.get("borrador_fuente"))
        print("borrador:")
        print((item.get("borrador") or "")[:700])
        print("aviso_tasas", item.get("aviso_tasas"))
        if item.get("categoria") != "desconocido":
            print("FALLO: debía quedar desconocido")
            ok = False
        if not item.get("borrador"):
            print("FALLO: faltó borrador de banco")
            ok = False
        if item.get("estado") == "enviado":
            print("FALLO: se envió solo")
            ok = False
    # no aprobar, no enviar
    limpiar(item)
    print("prueba borrada")
    print("OK" if ok else "FALLO")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main() or 0)
