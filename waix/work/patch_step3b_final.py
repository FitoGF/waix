import sys

path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Inyectar en cloud_chat al inicio (después de 'def cloud_chat(text, ctx="", used=None, max_steps=None):')
target_cloud_def = 'def cloud_chat(text, ctx="", used=None, max_steps=None):'
cloud_injection = '''def cloud_chat(text, ctx="", used=None, max_steps=None):
    try:
        if 'casos' in globals() and casos is not None:
            c = casos.buscar(text, k=3)
            if c:
                casos_str = "\n".join([f"- Problema: {x['problema']}\n  Solución: {x['solucion'][:600]}" for x in c])
                text = f"Casos parecidos resueltos antes:\n{casos_str}\n\nConsulta actual: {text}"
    except Exception as e:
        print("Error buscando casos en cloud_chat:", e)
'''

if target_cloud_def in content and 'Error buscando casos en cloud_chat' not in content:
    content = content.replace(target_cloud_def, cloud_injection, 1)
    print("Cloud chat inyección OK")
else:
    print("Cloud chat ya inyectado o no encontrado")

# 2. Inyectar guardado en cloud_chat al terminar con éxito
# Buscamos donde retorna el reply final en cloud_chat (return "\n".join(keep).strip())
target_return = '    return "\n".join(keep).strip()'
# Queremos guardar justo antes del return final de cloud_chat
# Vamos a buscar la última ocurrencia dentro de cloud_chat o una línea única
index_cloud = content.find('def cloud_chat')
# Buscamos el return al final de cloud_chat
# El return final está antes de def local_chat o el final del archivo
