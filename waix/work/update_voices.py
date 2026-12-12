import re

path = '/data/data/com.termux/files/home/waix/www/index.html'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

new_options = '''        <option value="es-MX-JorgeNeural">Español (MX) - Jorge (Masculino)</option>
        <option value="es-MX-DaliaNeural">Español (MX) - Dalia (Femenino)</option>
        <option value="es-ES-AlvaroNeural">Español (ES) - Álvaro (Masculino)</option>
        <option value="es-ES-ElviraNeural">Español (ES) - Elvira (Femenino)</option>
        <option value="en-US-AndrewNeural">English (US) - Andrew (Male)</option>
        <option value="en-US-EmmaNeural">English (US) - Emma (Female)</option>
        <option value="pt-BR-AntonioNeural">Português (BR) - Antônio (Masculino)</option>
        <option value="pt-BR-FranciscaNeural">Português (BR) - Francisca (Feminino)</option>'''

# Reemplazar el bloque de opciones del select id="cfgVoice"
pattern = r'(<select id="cfgVoice"[^>]*>).*?(</select>)'
replacement = r'\1\n' + new_options + r'\n      \2'

new_content, count = re.subn(pattern, replacement, content, flags=re.DOTALL)
if count > 0:
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("SUCCESS: index.html updated, count=", count)
else:
    print("ERROR: cfgVoice select not found")
