import re

with open('/data/data/com.termux/files/home/waix/www/index.html', 'r') as f:
    html = f.read()

# Vamos a revisar cómo llama index.html al endpoint de upload en el LiveMode
print('=== Fragmento liveMediaRecorder.onstop ===')
start = html.find('liveMediaRecorder.onstop')
if start != -1:
    print(html[start:start+1200])

with open('/data/data/com.termux/files/home/waix/bin/waix-api.py', 'r') as f:
    api = f.read()

print('=== Fragmento handle_upload ===')
start_up = api.find('def handle_upload')
if start_up != -1:
    print(api[start_up:start_up+1200])
