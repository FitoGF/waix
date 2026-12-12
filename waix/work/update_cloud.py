import os

path = os.path.expanduser('~/waix/bin/waix-api.py')
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Inyectar casos en prompt de cloud_chat
cloud_target = '''    prompt = (f"HISTORIAL RECIENTE:\n{conv}\n\n" if conv else "") + (ctx or "") + f"MENSAJE ACTUAL DEL USUARIO:\n{text}\n"
'''
cloud_replace = '''    cases_prefix = ""
    try:
        if 'casos' in globals() and casos is not None:
            res = casos.buscar(text, k=3)
            if res:
                lines = [f"- Problema: {c[1]}\n  Solución: {c[2][:600]}" for c in res]
                cases_prefix = "Casos parecidos resueltos antes:\n" + "\n".join(lines) + "\n\n"
    except Exception as e:
        print("Error buscando casos en cloud_chat:", e)

    prompt = cases_prefix + (f"HISTORIAL RECIENTE:\n{conv}\n\n" if conv else "") + (ctx or "") + f"MENSAJE ACTUAL DEL USUARIO:\n{text}\n"
'''

if cloud_target in content and 'cases_prefix = ""' not in content.split('def cloud_chat')[1]:
    content = content.replace(cloud_target, cloud_replace, 1)
    print("cloud_chat prompt modified")
else:
    print("cloud_target not found or already modified")

# 2. Guardar en casos al terminar cloud_chat con éxito
save_target = '''    if reply:
        hist_add("assistant", reply)
        return reply'''

save_replace = '''    if reply:
        hist_add("assistant", reply)
        try:
            if 'casos' in globals() and casos is not None and reply:
                casos.guardar(text[:500], reply[:1500], fuente=modelo)
        except Exception as e:
            print("Error guardando caso en cloud_chat:", e)
        return reply'''

if save_target in content and 'casos.guardar' not in content:
    content = content.replace(save_target, save_replace, 1)
    print("cloud_chat success save modified")
else:
    print("save_target not found or already modified")

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
