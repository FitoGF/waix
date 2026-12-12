#!/data/data/com.termux/files/usr/bin/python3
"""Atajo de la agenda de contactos de Waix."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agente_mensajes as m
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "ayuda"):
    print("Uso: agenda.py listar | categoria <numero|id> <cliente|desconocido|familiar|amigo|spam> [nombre]")
    print("     agenda.py agregar --nombre N --whatsapp W|--telegram T [--categoria C]")
    sys.exit(0)
cmd = sys.argv[1].lower()
if cmd in ("listar", "ls"):
    sys.argv = [sys.argv[0], "agenda"]
else:
    sys.argv = [sys.argv[0]] + sys.argv[1:]
sys.exit(m.main(sys.argv) or 0)
