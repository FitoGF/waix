#!/usr/bin/env python3
import os
import sys
import base64
import argparse
from email.mime.text import MIMEText

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import google_common

def get_header(headers, name):
    for h in headers:
        if h.get("name", "").lower() == name.lower():
            return h.get("value", "")
    return ""

def extract_body(payload):
    if "parts" in payload:
        for part in payload["parts"]:
            if part.get("mimeType") == "text/plain" and "data" in part.get("body", {}):
                data = part["body"]["data"]
                return base64.urlsafe_b64decode(data.encode("ASCII")).decode("utf-8", errors="replace")
        for part in payload["parts"]:
            res = extract_body(part)
            if res:
                return res
    elif "body" in payload and "data" in payload["body"]:
        data = payload["body"]["data"]
        return base64.urlsafe_b64decode(data.encode("ASCII")).decode("utf-8", errors="replace")
    return ""

def cmd_buscar(args):
    if args.dry_run:
        print(f"[DRY-RUN] Buscaría mensajes con query: '{args.q}', max: {args.n}")
        return
    s = google_common.svc("gmail", "v1")
    res = s.users().messages().list(userId="me", q=args.q, maxResults=args.n).execute()
    msgs = res.get("messages", [])
    if not msgs:
        print("No se encontraron mensajes.")
        return
    for m in msgs:
        m_id = m["id"]
        detail = s.users().messages().get(userId="me", id=m_id, format="metadata", metadataHeaders=["From", "Subject", "Date"]).execute()
        headers = detail.get("payload", {}).get("headers", [])
        de = get_header(headers, "From")
        asunto = get_header(headers, "Subject")
        fecha = get_header(headers, "Date")
        snippet = detail.get("snippet", "")
        print(f"ID: {m_id} | Fecha: {fecha} | De: {de} | Asunto: {asunto}")
        print(f"  Snippet: {snippet}\n")

def cmd_leer(args):
    if args.dry_run:
        print(f"[DRY-RUN] Leería el mensaje con ID: {args.id}")
        return
    s = google_common.svc("gmail", "v1")
    detail = s.users().messages().get(userId="me", id=args.id, format="full").execute()
    headers = detail.get("payload", {}).get("headers", [])
    de = get_header(headers, "From")
    asunto = get_header(headers, "Subject")
    fecha = get_header(headers, "Date")
    print(f"ID: {args.id}")
    print(f"De: {de}")
    print(f"Fecha: {fecha}")
    print(f"Asunto: {asunto}")
    print("-" * 40)
    body = extract_body(detail.get("payload", {}))
    if not body:
        body = detail.get("snippet", "")
    print(body[:4000])

def cmd_borrador(args):
    if args.dry_run:
        print(f"[DRY-RUN] Crearía borrador:")
        print(f"  Para: {args.para}")
        print(f"  Asunto: {args.asunto}")
        print(f"  Cuerpo:\n{args.cuerpo}")
        return
    msg = MIMEText(args.cuerpo)
    msg["to"] = args.para
    msg["subject"] = args.asunto
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("ASCII")
    s = google_common.svc("gmail", "v1")
    draft = s.users().drafts().create(userId="me", body={"message": {"raw": raw}}).execute()
    print(f"Borrador creado OK. ID: {draft.get('id')}")

def main():
    parser = argparse.ArgumentParser(description="Gestor de Gmail de Waix")
    subparsers = parser.add_subparsers(dest="subcmd", required=True)

    # buscar
    p_buscar = subparsers.add_parser("buscar")
    p_buscar.add_argument("q", help="Término de búsqueda")
    p_buscar.add_argument("-n", type=int, default=10, help="Número de resultados")
    p_buscar.add_argument("--dry-run", action="store_true", help="Modo simulación")
    p_buscar.set_defaults(func=cmd_buscar)

    # leer
    p_leer = subparsers.add_parser("leer")
    p_leer.add_argument("id", help="ID del mensaje")
    p_leer.add_argument("--dry-run", action="store_true", help="Modo simulación")
    p_leer.set_defaults(func=cmd_leer)

    # borrador
    p_borrador = subparsers.add_parser("borrador")
    p_borrador.add_argument("--para", required=True, help="Destinatario")
    p_borrador.add_argument("--asunto", required=True, help="Asunto del correo")
    p_borrador.add_argument("--cuerpo", required=True, help="Cuerpo del mensaje")
    p_borrador.add_argument("--dry-run", action="store_true", help="Modo simulación")
    p_borrador.set_defaults(func=cmd_borrador)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
