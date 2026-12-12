import os, re

html_path = '/data/data/com.termux/files/home/waix/www/index.html'
api_path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'

with open(html_path, 'r') as f:
    html = f.read()

with open(api_path, 'r') as f:
    api = f.read()

print('=== MONITOR INTERNO WAWIX ===')
print('1. Selector de Idioma (Francés/Portugués):', 'fr' in html and 'pt' in html)
print('2. Botón Hablar conectado a TTS:', 'hablar' in html or 'speech' in html)
print('3. Endpoint /api/tts o soporte de voz en API:', 'tts' in api or 'say' in api or 'hablar' in api)
print('4. Recepción de parámetro lang en API:', 'lang' in api)

# Vamos a asegurar que /api/tts exista en la API para que el botón de hablar reproduzca audio real.
if 'def handle_tts' not in api and '@app.route("/api/tts"' not in api:
    print('Falta implementar /api/tts robusto en la API. Lo agregaremos ahora.')
