with open('/data/data/com.termux/files/home/waix/bin/waix-api.py', 'r') as f:
    code = f.read()

if '/api/speak' not in code:
    endpoint = '''
@app.route('/api/speak', methods=['POST'])
def api_speak():
    data = request.json or {}
    text = data.get('text', '')
    voice = data.get('voice', 'es-MX-JorgeNeural')
    rate = data.get('rate', '-8%')
    if not text:
        return jsonify({'error': 'no text'}), 400
    try:
        import subprocess
        # Intentar usar edge-tts + termux-media-player si está disponible, o termux-tts-speak
        cmd = f"edge-tts --voice '{voice}' --rate '{rate}' --text {repr(text)} --write-media /data/data/com.termux/files/home/waix/cache/tts.mp3 && termux-media-player play /data/data/com.termux/files/home/waix/cache/tts.mp3"
        res = subprocess.run(cmd, shell=True)
        if res.returncode != 0:
            subprocess.run(["termux-tts-speak", text])
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
'''
    code = code.replace("if __name__ == '__main__':", endpoint + "\n\nif __name__ == '__main__':")
    with open('/data/data/com.termux/files/home/waix/bin/waix-api.py', 'w') as f:
        f.write(code)
    print("Endpoint /api/speak agregado")
else:
    print("/api/speak ya existe")
