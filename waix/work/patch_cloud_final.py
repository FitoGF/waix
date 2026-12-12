path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Inyectar búsqueda de casos en cloud_chat
target_def = 'def cloud_chat(text, ctx="", used=None, max_steps=None):'
inj_search = '''def cloud_chat(text, ctx="", used=None, max_steps=None):
    try:
        if 'casos' in globals() and casos is not None:
            c = casos.buscar(text, k=3)
            if c:
                casos_str = "\n".join([f"- Problema: {x['problema']}\n  Solución: {x['solucion'][:600]}" for x in c])
                text = f"Casos parecidos resueltos antes:\n{casos_str}\n\nConsulta actual: {text}"
    except Exception as e:
        print("Error buscando casos en cloud_chat:", e)
'''

if target_def in content and 'Error buscando casos en cloud_chat' not in content:
    content = content.replace(target_def, inj_search, 1)
    print("Cloud search inyectado")
else:
    print("Cloud search ya estaba o no encontrado")

# 2. Inyectar guardado de casos al final de cloud_chat (antes del último return de cloud_chat)
# Buscamos la sección final de cloud_chat:
#     return "\n".join(keep).strip()
# Reemplazamos ese return exacto que está al final de cloud_chat

target_return = '    return "\n".join(keep).strip()'

inj_save = '''    res_final = "\n".join(keep).strip()
    try:
        if 'casos' in globals() and casos is not None and res_final and not _find_tool(res_final):
            casos.guardar(text[:500], res_final[:1500], fuente=LAST_MODEL[0] if 'LAST_MODEL' in globals() else "cloud")
    except Exception as e:
        print("Error guardando caso en cloud_chat:", e)
    return res_final'''

# Como local_chat y cloud_chat pueden tener el mismo return, reemplazamos la última ocurrencia (cloud_chat)
if target_return in content:
    # Dividimos por el return y reemplazamos la última parte
    parts = content.rsplit(target_return, 1)
    content = parts[0] + inj_save + parts[1]
    print("Cloud save inyectado")
else:
    print("Return target no encontrado")

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
