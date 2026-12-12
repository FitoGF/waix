#!/usr/bin/env python3
import os
import sys
import argparse
from datetime import datetime, timedelta, timezone

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import google_common

TIMEZONE = "America/Sao_Paulo"

def parse_dt(dt_str):
    dt = datetime.strptime(dt_str.strip(), "%Y-%m-%d %H:%M")
    return dt.strftime("%Y-%m-%dT%H:%M:00-03:00")

def cmd_listar(args):
    if google_common.DRY:
        print(f"[DRY-RUN] Listar\u00eda eventos de los pr\u00f3ximos {args.dias} d\u00edas")
        return
    service = google_common.svc("calendar", "v3")
    now = datetime.now(timezone.utc).isoformat()
    time_max = (datetime.now(timezone.utc) + timedelta(days=args.dias)).isoformat()
    events_result = service.events().list(
        calendarId="primary",
        timeMin=now,
        timeMax=time_max,
        singleEvents=True,
        orderBy="startTime"
    ).execute()
    items = events_result.get("items", [])
    if not items:
        print("No hay eventos programados.")
        return
    for item in items:
        start = item["start"].get("dateTime", item["start"].get("date"))
        summary = item.get("summary", "(Sin t\u00edtulo)")
        eid = item.get("id", "")
        print(f"{start} | {summary} | ID: {eid}")

def cmd_crear(args):
    summary_text = (
        f"T\u00edtulo: {args.titulo}\n"
        f"Inicio: {args.inicio}\n"
        f"Fin:    {args.fin}\n"
        f"Lugar:  {args.lugar or '-'}\n"
        f"Desc:   {args.desc or '-'}"
    )
    if not args.confirmado:
        print("Resumen del evento a crear:")
        print(summary_text)
        print("Ped\u00ed confirmaci\u00f3n al usuario, luego repet\u00ed con --confirmado")
        return

    start_iso = parse_dt(args.inicio)
    end_iso = parse_dt(args.fin)

    body = {
        "summary": args.titulo,
        "start": {"dateTime": start_iso, "timeZone": TIMEZONE},
        "end": {"dateTime": end_iso, "timeZone": TIMEZONE},
    }
    if args.lugar:
        body["location"] = args.lugar
    if args.desc:
        body["description"] = args.desc

    if google_common.DRY:
        print("[DRY-RUN] Crear\u00eda evento en Google Calendar:")
        print(summary_text)
        return

    service = google_common.svc("calendar", "v3")
    event = service.events().insert(calendarId="primary", body=body).execute()
    print(f"Evento creado con \u00e9xito. ID: {event.get('id')} | Link: {event.get('htmlLink')}")

def main():
    if "--dry-run" in sys.argv:
        sys.argv.remove("--dry-run")
        google_common.DRY = True

    parser = argparse.ArgumentParser(description="Google Calendar CLI")
    subparsers = parser.add_subparsers(dest="subcmd", required=True)

    p_list = subparsers.add_parser("listar", help="Listar eventos pr\u00f3ximos")
    p_list.add_argument("--dias", type=int, default=7, help="D\u00edas hacia adelante")

    p_crear = subparsers.add_parser("crear", help="Crear nuevo evento")
    p_crear.add_argument("--titulo", required=True, help="T\u00edtulo del evento")
    p_crear.add_argument("--inicio", required=True, help="YYYY-MM-DD HH:MM")
    p_crear.add_argument("--fin", required=True, help="YYYY-MM-DD HH:MM")
    p_crear.add_argument("--lugar", default=None, help="Ubicaci\u00f3n")
    p_crear.add_argument("--desc", default=None, help="Descripci\u00f3n")
    p_crear.add_argument("--confirmado", action="store_true", help="Confirmaci\u00f3n obligatoria")

    args = parser.parse_args()

    if args.subcmd == "listar":
        cmd_listar(args)
    elif args.subcmd == "crear":
        cmd_crear(args)

if __name__ == "__main__":
    main()
