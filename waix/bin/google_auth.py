#!/usr/bin/env python3
import os
import sys
import glob
import shutil
import subprocess
import webbrowser
from google_auth_oauthlib.flow import InstalledAppFlow

# Asegurar import de google_common desde el mismo directorio
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from google_common import SCOPES, DIR, CS, TOK

def main():
    dry_run = "--dry-run" in sys.argv

    if dry_run:
        print(f"CS existe: {os.path.exists(CS)} ({CS})")
        print(f"TOK existe: {os.path.exists(TOK)} ({TOK})")
        print(f"Scopes ({len(SCOPES)}):")
        for s in SCOPES:
            print(f"  - {s}")
        return

    if not os.path.exists(CS):
        downloads_pattern = os.path.expanduser("~/storage/downloads/client_secret*.json")
        candidates = glob.glob(downloads_pattern)
        if not candidates:
            sys.exit("Falta client_secret.json en Descargas")
        # Seleccionar el más nuevo por mtime
        newest = max(candidates, key=os.path.getmtime)
        os.makedirs(DIR, exist_ok=True)
        shutil.copy2(newest, CS)
        os.chmod(CS, 0o600)
        print(f"Copiado {newest} a {CS}. Ya puedes borrar el archivo de Descargas.")

    # Monkeypatch para abrir URL en navegador nativo vía Termux
    webbrowser.open = lambda u, *a, **k: subprocess.Popen(["termux-open-url", u])

    flow = InstalledAppFlow.from_client_secrets_file(CS, SCOPES)
    creds = flow.run_local_server(
        host="127.0.0.1",
        port=8765,
        open_browser=True,
        authorization_prompt_message="Si no se abre el navegador, abre: {url}",
        success_message="Listo, Waix autorizado. Vuelve a Termux."
    )

    with open(TOK, "w", encoding="utf-8") as f:
        f.write(creds.to_json())
    os.chmod(TOK, 0o600)
    print("Autorizado OK")

if __name__ == "__main__":
    main()
