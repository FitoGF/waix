#!/data/data/com.termux/files/usr/bin/python3
import os, time, shutil
path = os.path.expanduser("~/.waix/equipo/memoria_compartida.md")
stamp = time.strftime("%Y-%m-%dT%H:%M:%S-03:00")
line = (
    "\n- %s GROK: dejé lista la agenda de contactos (~/.waix/agenda.json, permiso 600) y el aviso en la app cuando alguien escribe por WhatsApp (0708) o por el bot de Telegram. "
    "Categorías: dueño, cliente, desconocido, familiar, amigo, spam. FitoGF (wa 55000000000, tg 0000000) es dueño. El 55000000000 quedó como desconocido, como pidió FitoGF. "
    "El vigilante mira WhatsApp cada minuto; Telegram se engancha al bot que ya existía (sin segundo getUpdates). "
    "Si es cliente o desconocido, Waix prepara un borrador de agente de PLUTVS BANK y no lo envía hasta que FitoGF apruebe, edite o descarte (app Mensajes, comando o Telegram). Familiares y amigos: solo aviso, sin borrador de banco. "
    "Nunca pide claves, nunca mueve dinero, no promete tasas sin la fuente del día y avisa la ventana de 24 h de WhatsApp. "
    "Página http://127.0.0.1:8787/mensajes.html (sin APK nueva). Enseñanza: diccionario, normas, retención 92-95 y 4 ejemplos LoRA (activo=False). "
    "Prueba con un wa_id falso: se clasificó, avisó, armó borrador y se borró; no se envió nada a nadie real. Respaldos .bak-msj1127.\n"
) % stamp
txt = open(path, encoding="utf-8").read() if os.path.isfile(path) else ""
if "agenda de contactos" in txt and "bak-msj1127" in txt:
    print("memoria ya tenía la nota")
else:
    bak = path + ".bak-msj1127"
    if os.path.isfile(path) and not os.path.isfile(bak):
        shutil.copy2(path, bak)
        print("bak memoria")
    with open(path, "a", encoding="utf-8") as f:
        f.write(line)
    print("memoria ok", stamp)
