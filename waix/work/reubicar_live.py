import os

path = os.path.expanduser('~/waix/www/index.html')
with open(path, 'r', encoding='utf-8') as f:
    html = f.read()

# Quitar botón Live del dropdown superior si está
old_dropdown_live = '<button class="btn-top" onclick="toggleLiveMode(); toggleMenuDropdown();" id="btnLive" style="width: 100%; text-align: left;">🎙️ Live</button>'
if old_dropdown_live in html:
    html = html.replace(old_dropdown_live + '\n', '')
    html = html.replace(old_dropdown_live, '')

# Reemplazar la barra de input para poner Live a la derecha del botón enviar
old_input_bar = '''  <div class="input-bar">
    <button class="btn-send" id="clip" type="button" title="Adjuntar" style="background:none;font-size:20px">📎</button>
    <input id="file" type="file" accept="image/*,audio/*,video/*" style="display:none">
    <textarea id="inp" rows="1" placeholder="Escribile a Waix..." oninput="autoResize(this)" onkeydown="if(event.key==='Enter'&&!event.shiftKey){event.preventDefault();submitText();}"></textarea>
    <button class="btn-send" onclick="submitText()">➤</button>
  </div>'''

new_input_bar = '''  <div class="input-bar">
    <button class="btn-send" id="clip" type="button" title="Adjuntar" style="background:none;font-size:20px">📎</button>
    <input id="file" type="file" accept="image/*,audio/*,video/*" style="display:none">
    <textarea id="inp" rows="1" placeholder="Escribile a Waix..." oninput="autoResize(this)" onkeydown="if(event.key==='Enter'&&!event.shiftKey){event.preventDefault();submitText();}"></textarea>
    <button class="btn-send" onclick="submitText()" title="Enviar">➤</button>
    <button class="btn-send" id="btnLive" onclick="toggleLiveMode()" title="🎙️ Live" style="background:var(--border);font-size:18px">🎙️</button>
  </div>'''

if old_input_bar in html:
    html = html.replace(old_input_bar, new_input_bar)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("OK")
else:
    print("ERROR: old_input_bar no coincide")
