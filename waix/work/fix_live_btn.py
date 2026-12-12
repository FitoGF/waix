path = '/data/data/com.termux/files/home/waix/www/index.html'
with open(path, 'r', encoding='utf-8') as f:
    html = f.read()

# Añadir botón btnLive al top-actions
target = '<button class="btn-top" onclick="openConfigModal()"'
replacement = '<button class="btn-top" onclick="toggleLiveMode()" id="btnLive">🎙️ Live</button>\n    <button class="btn-top" onclick="openConfigModal()"'

if target in html and 'id="btnLive"' not in html:
    html = html.replace(target, replacement, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Botón Live insertado correctamente en top-actions.")
else:
    print("Ya estaba o no se encontró el target.")
