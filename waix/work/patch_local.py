import os, re

path = os.path.expanduser('~/waix/bin/waix-api.py')
with open(path, 'r', encoding='utf-8') as f:
    code = f.read()

local_func = '''
def local_chat(text):
    import urllib.request, json
    try:
        req = urllib.request.Request(
            "http://127.0.0.1:8080/v1/chat/completions",
            data=json.dumps({
                "model": "qwen0.5",
                "messages": [
                    {"role": "system", "content": "Sos Waix, respondé breve en el idioma del usuario"},
                    {"role": "user", "content": text}
                ],
                "max_tokens": 256,
                "temperature": 0.7
            }).encode('utf-8'),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return data['choices'][0]['message']['content']
    except Exception as e:
        print("Error local_chat:", e)
        return None
'''

if 'def local_chat' not in code:
    code = local_func + "\n" + code

# Reemplazar el retorno de límite alcanzado por fallback a local_chat
target = '''        if out is None:
            return "⚠️ Límite gratuito de las IAs alcanzado'''

replacement = '''        if out is None:
            r = local_chat(text)
            if r:
                LAST_MODEL[0] = "modelo local"
                return r
            return "⚠️ Límite gratuito de las IAs alcanzado'''

if target in code:
    code = code.replace(target, replacement, 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Parche aplicado con éxito.")
