#!/usr/bin/env python3
import os
import sys
import json
import argparse
from pathlib import Path

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import google_common
from google_common import svc
from googleapiclient.http import MediaFileUpload

def extract_text_from_doc(doc):
    text = []
    for elem in doc.get('body', {}).get('content', []):
        p = elem.get('paragraph')
        if p:
            for el in p.get('elements', []):
                tr = el.get('textRun')
                if tr and 'content' in tr:
                    text.append(tr['content'])
    return ''.join(text)

def main():
    if "--dry-run" in sys.argv:
        sys.argv.remove("--dry-run")
        google_common.DRY = True

    parser = argparse.ArgumentParser(description="Google Drive/Docs/Sheets CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    # drive_listar
    p_dl = sub.add_parser("drive_listar")
    p_dl.add_argument("-q", default="", help="Filtro de búsqueda")

    # drive_subir
    p_ds = sub.add_parser("drive_subir")
    p_ds.add_argument("ruta", help="Ruta local del archivo")
    p_ds.add_argument("--carpeta", default=None, help="ID de carpeta en Drive")

    # doc_crear
    p_dc = sub.add_parser("doc_crear")
    p_dc.add_argument("--titulo", required=True, help="Título del documento")
    p_dc.add_argument("--texto", default=None, help="Texto inicial")

    # doc_leer
    p_dr = sub.add_parser("doc_leer")
    p_dr.add_argument("id", help="ID del documento")

    # doc_agregar
    p_da = sub.add_parser("doc_agregar")
    p_da.add_argument("id", help="ID del documento")
    p_da.add_argument("--texto", required=True, help="Texto a agregar")

    # hoja_crear
    p_hc = sub.add_parser("hoja_crear")
    p_hc.add_argument("--titulo", required=True, help="Título de la hoja")

    # hoja_leer
    p_hr = sub.add_parser("hoja_leer")
    p_hr.add_argument("id", help="ID de la hoja")
    p_hr.add_argument("--rango", default="A1:Z50", help="Rango a leer")

    # hoja_escribir
    p_he = sub.add_parser("hoja_escribir")
    p_he.add_argument("id", help="ID de la hoja")
    p_he.add_argument("--rango", required=True, help="Rango a escribir")
    p_he.add_argument("--valores", required=True, help="Valores en JSON (lista de filas)")

    # hoja_agregar
    p_ha = sub.add_parser("hoja_agregar")
    p_ha.add_argument("id", help="ID de la hoja")
    p_ha.add_argument("--valores", required=True, help="Valores en JSON (lista de filas)")

    args = parser.parse_args()

    if args.cmd == "drive_listar":
        if google_common.DRY:
            print(f"[DRY-RUN] Listaría archivos en Drive con filtro: '{args.q}'")
            return
        d = svc("drive", "v3")
        query = "trashed = false"
        if args.q:
            query += f" and name contains '{args.q}'"
        res = d.files().list(q=query, fields="files(id, name, mimeType)").execute()
        for f in res.get("files", []):
            print(f"{f.get('id')}  {f.get('name')}  ({f.get('mimeType')})")

    elif args.cmd == "drive_subir":
        if google_common.DRY:
            print(f"[DRY-RUN] Subiría {args.ruta} a Drive (carpeta: {args.carpeta})")
            return
        if not os.path.exists(args.ruta):
            sys.exit(f"Archivo no existe: {args.ruta}")
        d = svc("drive", "v3")
        meta = {"name": os.path.basename(args.ruta)}
        if args.carpeta:
            meta["parents"] = [args.carpeta]
        media = MediaFileUpload(args.ruta, resumable=True)
        f = d.files().create(body=meta, media_body=media, fields="id, name").execute()
        print(f"Subido: {f.get('name')} (ID: {f.get('id')})")

    elif args.cmd == "doc_crear":
        if google_common.DRY:
            print(f"[DRY-RUN] Crearía Google Doc: '{args.titulo}' con texto inicial: {args.texto is not None}")
            return
        docs = svc("docs", "v1")
        doc = docs.documents().create(body={"title": args.titulo}).execute()
        doc_id = doc.get("documentId")
        if args.texto:
            reqs = [{"insertText": {"location": {"index": 1}, "text": args.texto}}]
            docs.documents().batchUpdate(documentId=doc_id, body={"requests": reqs}).execute()
        print(f"Doc creado: {doc_id}")

    elif args.cmd == "doc_leer":
        if google_common.DRY:
            print(f"[DRY-RUN] Leería texto de Google Doc ID: {args.id}")
            return
        docs = svc("docs", "v1")
        doc = docs.documents().get(documentId=args.id).execute()
        print(extract_text_from_doc(doc))

    elif args.cmd == "doc_agregar":
        if google_common.DRY:
            print(f"[DRY-RUN] Agregaría texto a Google Doc ID: {args.id}")
            return
        docs = svc("docs", "v1")
        doc = docs.documents().get(documentId=args.id).execute()
        end_idx = 1
        content = doc.get('body', {}).get('content', [])
        if content:
            end_idx = max(1, content[-1].get('endIndex', 1) - 1)
        reqs = [{"insertText": {"location": {"index": end_idx}, "text": args.texto}}]
        docs.documents().batchUpdate(documentId=args.id, body={"requests": reqs}).execute()
        print(f"Texto agregado a doc: {args.id}")

    elif args.cmd == "hoja_crear":
        if google_common.DRY:
            print(f"[DRY-RUN] Crearía Google Sheet: '{args.titulo}'")
            return
        sheets = svc("sheets", "v4")
        sheet = sheets.spreadsheets().create(body={"properties": {"title": args.titulo}}).execute()
        print(f"Hoja creada: {sheet.get('spreadsheetId')}")

    elif args.cmd == "hoja_leer":
        if google_common.DRY:
            print(f"[DRY-RUN] Leería Google Sheet ID: {args.id}, rango: {args.rango}")
            return
        sheets = svc("sheets", "v4")
        res = sheets.spreadsheets().values().get(spreadsheetId=args.id, range=args.rango).execute()
        rows = res.get("values", [])
        for r in rows:
            print(r)

    elif args.cmd == "hoja_escribir":
        vals = json.loads(args.valores)
        if google_common.DRY:
            print(f"[DRY-RUN] Escribiría en Google Sheet ID: {args.id}, rango: {args.rango}, filas: {len(vals)}")
            return
        sheets = svc("sheets", "v4")
        body = {"values": vals}
        res = sheets.spreadsheets().values().update(
            spreadsheetId=args.id, range=args.rango,
            valueInputOption="USER_ENTERED", body=body).execute()
        print(f"Celdas actualizadas: {res.get('updatedCells')}")

    elif args.cmd == "hoja_agregar":
        vals = json.loads(args.valores)
        if google_common.DRY:
            print(f"[DRY-RUN] Agregaría filas a Google Sheet ID: {args.id}, filas: {len(vals)}")
            return
        sheets = svc("sheets", "v4")
        body = {"values": vals}
        res = sheets.spreadsheets().values().append(
            spreadsheetId=args.id, range="A1",
            valueInputOption="USER_ENTERED", body=body).execute()
        print(f"Filas agregadas: {res.get('updates', {}).get('updatedRows')}")

if __name__ == "__main__":
    main()
