#!/data/data/com.termux/files/usr/bin/python3
"""Vigilante liviano: cada ~1 min lee WhatsApp /leer y registra en la bandeja.

Telegram no se sondea aquí: el bot ya hace getUpdates. El gancho está en telegram.py.
"""
import os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agente_mensajes as am

LOG = os.path.expanduser("~/waix/work/vigilante_mensajes.log")
INTERVALO = 120  # 06/12: 60 s superaba el limite diario gratis de Cloudflare KV

def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S") + " " + str(msg)
    if sys.stdout.isatty(): print(line, flush=True)
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass

def una_pasada():
    am.asegurar_semilla()
    r = am.procesar_whatsapp(marcar=True)
    if not r.get("ok"):
        log("leer: " + str(r.get("error") or "error"))
        return r
    n = r.get("procesados") or 0
    if n:
        log("procesados %s: %s" % (n, ",".join(r.get("items") or [])))
    return r

def main():
    una = "--una-vez" in sys.argv
    if una:
        r = una_pasada()
        sys.exit(0 if r.get("ok") else 1)
    log("inicio vigilante (intervalo %ss)" % INTERVALO)
    while True:
        try:
            una_pasada()
        except Exception as e:
            log("error: " + type(e).__name__)
            try:
                traceback.print_exc()
            except Exception:
                pass
        espera = INTERVALO
        # 06/12: el cupo KV de hoy ya iba en 90% (por el ritmo viejo); hasta el reinicio (21:00) espaciar
        if time.strftime("%Y-%m-%d") == "2026-12-06" and int(time.strftime("%H")) < 21:
            espera = 300
        time.sleep(espera)

if __name__ == "__main__":
    main()
