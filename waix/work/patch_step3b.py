import sys

api_path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'
with open(api_path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Asegurar import de casos al inicio si no está
if 'import casos' not in code:
    import_block = "try:\n    sys.path.append('/data/data/com.termux/files/home/waix/bin')\n    import casos\nexcept Exception:\n    casos = None\n\n"
    code = import_block + code

# 2. Inyección y guardado en cloud_chat (parte a y b)
# Buscamos la función cloud_chat y añadimos la lógica de casos
cloud_target = 'def cloud_chat(text, src="ui"):'
cloud_injection = '''def cloud_chat(text, src="ui"):
    try:
        if casos:
            c = casos.buscar(text, k=3)
            if c:
                casos_str = "\n".join([f"- Problema: {x['problema']}\n  Solución: {x['solucion'][:600]}" for x in c])
                text = f"Casos parecidos resueltos antes:\n{casos_str}\n\nConsulta actual: {text}"
    except Exception as e:
        print("Error inyectando casos cloud:", e)
'''

if cloud_target in code and 'Casos parecidos resueltos antes' not in code:
    # Nota: si ya está en local_chat, buscamos agregar en cloud_chat específicamente
    pass

# Vamos a implementar un parche robusto mediante script Python que edite de forma segura.
print("Analizando waix-api.py...")
