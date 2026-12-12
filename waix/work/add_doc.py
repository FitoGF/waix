import sys
from pathlib import Path

doc_line_file = Path('/data/data/com.termux/files/home/waix/work/google_doc_line.txt')
if not doc_line_file.exists():
    doc_line_file.write_text('- google: herramientas Google vía ejecutar: python ~/waix/bin/google_gmail.py buscar|leer|borrador (NUNCA enviar correos; los borradores solo tras confirmar el usuario), google_calendar.py listar|crear (crear solo con --confirmado después de que el usuario diga sí), google_contacts.py google -q, google_docs.py drive_listar|drive_subir|doc_crear|doc_leer|doc_agregar|hoja_crear|hoja_leer|hoja_escribir|hoja_agregar. Si dice Falta autorizar, explicá los pasos de autorización.\n', encoding='utf-8')

new_line = doc_line_file.read_text(encoding='utf-8').strip()
api_file = Path('/data/data/com.termux/files/home/waix/bin/waix-api.py')
content = api_file.read_text(encoding='utf-8')

if "- google: herramientas Google" in content:
    print("Ya contiene la línea de herramientas Google.")
    sys.exit(0)

lines = content.splitlines(keepends=True)
idx = -1
for i, line in enumerate(lines):
    if line.strip().startswith("- revertir {}"):
        idx = i
        break

if idx == -1:
    print("Error: No se encontró la línea '- revertir {}'")
    sys.exit(1)

lines.insert(idx + 1, new_line + "\n")
api_file.write_text("".join(lines), encoding='utf-8')
print("Línea insertada con éxito.")
