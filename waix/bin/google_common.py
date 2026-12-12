import os
import sys
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
import googleapiclient.discovery

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/contacts.readonly",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/spreadsheets",
]

DIR = os.path.expanduser("~/.waix/google")
CS = os.path.join(DIR, "client_secret.json")
TOK = os.path.join(DIR, "token.json")

DRY = "--dry-run" in sys.argv

def creds():
    if not os.path.exists(TOK):
        sys.exit("Falta autorizar: python ~/waix/bin/google_auth.py")
    
    c = Credentials.from_authorized_user_file(TOK, SCOPES)
    if c and c.expired and c.refresh_token:
        c.refresh(Request())
        with open(TOK, "w", encoding="utf-8") as f:
            f.write(c.to_json())
        os.chmod(TOK, 0o600)
    return c

def svc(nombre, ver):
    return googleapiclient.discovery.build(nombre, ver, credentials=creds(), cache_discovery=False)
