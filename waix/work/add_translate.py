import re

path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Remove any @app.route block if present
idx = content.find('@app.route')
if idx != -1:
    content = content[:idx].rstrip() + '\n'

# Ensure /api/translate is not already inside
if 'if self.path.startswith("/api/translate")' not in content:
    target = '        if self.path.startswith("/api/memoria"):'
    translate_block = '''        if self.path.startswith("/api/translate"):\n            text = (body.get("text") or "").strip()\n            lang = (body.get("lang") or "en").strip()\n            if not text:\n                return self._json(400, {"error": "text required"})\n            prompt = f"Traducí al idioma {lang}. Devolvé SOLO la traducción:\\n{text}"\n            res = cloud_chat(prompt)\n            return self._json(200, {"translated": res if res else text})\n'''
    content = content.replace(target, translate_block + target, 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print('waix-api.py updated')
