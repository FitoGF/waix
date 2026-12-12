import sys

path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

target = '- google: herramientas Google vía ejecutar: python ~/waix/bin/google_gmail.py buscar|leer|borrador (NUNCA enviar correos; borrador solo tras confirmar el usuario), google_calendar.py listar|crear (crear solo con --confirmado tras un sí del usuario), google_contacts.py google -q X, google_docs.py drive_listar|drive_subir|doc_crear|doc_leer|doc_agregar|hoja_crear|hoja_leer|hoja_escribir|hoja_agregar. Agregá --dry-run para probar. Si dice "Falta autorizar", explicá los pasos al usuario. F-Droid: python ~/waix/bin/fdroid.py (solo si el usuario lo pide).'

line_to_add = '- cuentas propias: si el usuario pide crear tu cuenta (Google/Gmail, GitHub, etc.), explicá: 1) desbloquear 🔐 Bóveda, 2) tocar 👤 Cuentas → \'Crear cuenta de Google\' (abre la página oficial y guarda una contraseña fuerte en la bóveda), 3) seguir la checklist, usando 📋 Copiar contraseña (nunca la muestres), número del propio Pixel para el SMS, el usuario escribe el código y resuelve el captcha, 4) escribir el correo final y tocar ✅ Confirmar. Orden: Google → proyecto Google Cloud + OAuth (google_auth.py) con esa cuenta → GitHub con el Gmail nuevo → gh auth login. Estado: python ~/waix/bin/cuentas.py estado. Nunca envíes formularios por el usuario.'

if target in content:
    if line_to_add not in content:
        new_content = content.replace(target, target + '\n' + line_to_add)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print('Modificación realizada con éxito.')
    else:
        print('La línea ya estaba presente.')
else:
    print('Target no encontrado.')
