import json, urllib.request, urllib.parse

# Verificamos index.html y waix-api.py por el soporte de idioma y voz
with open('/data/data/com.termux/files/home/waix/www/index.html', 'r') as f:
    html = f.read()

with open('/data/data/com.termux/files/home/waix/bin/waix-api.py', 'r') as f:
    api = f.read()

print('--- MONITOR INTERNO DE ACCIONES WAIESTAS ---')
print(f'index.html tamaño: {len(html)} bytes')
print(f'Soporte francés en UI: {"Français" in html or "fr" in html}')
print(f'Soporte de voz (hablar) en UI: {"hablar" in html or "speech" in html or "TTS" in html}')
print(f'Manejo de idioma en API: {"lang" in api}')
print(f'Manejo de voz en API: {"voice" in api or "tts" in api}')

