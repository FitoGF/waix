path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Encontrar el return final de cloud_chat
# Buscamos 'return "\n".join(keep).strip()' dentro de cloud_chat
# Vamos a reemplazar ese return por un bloque que guarde y luego retorne.

target = '    return "\n".join(keep).strip()'

replacement = '''    res_final = "\n".join(keep).strip()
    try:
        if 'casos' in globals() and casos is not None and res_final and not _find_tool(res_final):
            casos.guardar(text[:500], res_final[:1500], fuente=LAST_MODEL[0] if 'LAST_MODEL' in globals() else "cloud")
    except Exception as e:
        print("Error guardando caso en cloud_chat:", e)
    return res_final'''

if target in content and 'Error guardando caso en cloud_chat' not in content:
    content = content.replace(target, replacement, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Cloud chat guardado inyectado OK")
else:
    print("No se encontró el target o ya estaba inyectado")
