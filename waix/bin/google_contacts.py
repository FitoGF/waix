#!/usr/bin/env python3
import os
import sys
import json
import argparse
import subprocess

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import google_common

def cmd_local(args):
    q = (args.q or "").lower()
    try:
        res = subprocess.run(["termux-contact-list"], capture_output=True, text=True)
        out = res.stdout.strip()
        if not out.startswith("["):
            print("Contactos locales no disponibles (Termux de Play Store sin Termux:API); us\u00e1: google_contacts.py google -q ...")
            sys.exit(1)
        contacts = json.loads(out)
    except FileNotFoundError:
        print("Contactos locales no disponibles (Termux de Play Store sin Termux:API); us\u00e1: google_contacts.py google -q ...")
        sys.exit(1)
    except Exception as e:
        if isinstance(e, SystemExit):
            raise
        print("Contactos locales no disponibles (Termux de Play Store sin Termux:API); us\u00e1: google_contacts.py google -q ...")
        sys.exit(1)

    for c in contacts:
        name = c.get("name", "") or ""
        number = c.get("number", "") or ""
        if not q or (q in name.lower() or q in number.lower()):
            print(f"{name} | {number}")

def cmd_google(args):
    if google_common.DRY:
        print(f"[DRY-RUN] Buscar\u00eda contactos de Google con query: '{args.q or ''}'")
        return
    service = google_common.svc("people", "v1")
    q = (args.q or "").strip()
    if q:
        res = service.people().searchContacts(
            query=q,
            readMask="names,phoneNumbers,emailAddresses"
        ).execute()
        results = res.get("results", [])
        for r in results:
            person = r.get("person", {})
            print_person(person)
    else:
        res = service.people().connections().list(
            resourceName="people/me",
            personFields="names,phoneNumbers,emailAddresses",
            pageSize=100
        ).execute()
        conns = res.get("connections", [])
        for person in conns:
            print_person(person)

def print_person(person):
    names = person.get("names", [])
    display_name = names[0].get("displayName", "(Sin nombre)") if names else "(Sin nombre)"
    phones = [p.get("value", "") for p in person.get("phoneNumbers", [])]
    emails = [e.get("value", "") for e in person.get("emailAddresses", [])]
    p_str = ", ".join(phones) if phones else "-"
    e_str = ", ".join(emails) if emails else "-"
    print(f"{display_name} | Tel: {p_str} | Email: {e_str}")

def main():
    if "--dry-run" in sys.argv:
        sys.argv.remove("--dry-run")
        google_common.DRY = True

    parser = argparse.ArgumentParser(description="Contactos Locales y Google")
    subparsers = parser.add_subparsers(dest="subcmd", required=True)

    p_loc = subparsers.add_parser("local", help="Contactos locales (termux-contact-list)")
    p_loc.add_argument("-q", default="", help="Filtro de b\u00fasqueda")

    p_goog = subparsers.add_parser("google", help="Contactos de Google People API")
    p_goog.add_argument("-q", default="", help="Filtro de b\u00fasqueda")

    args = parser.parse_args()

    if args.subcmd == "local":
        cmd_local(args)
    elif args.subcmd == "google":
        cmd_google(args)

if __name__ == "__main__":
    main()
