with open('/data/data/com.termux/files/home/waix/bin/waix-api.py', 'r') as f:
    code = f.read()

# Añadimos generación de TTS en handle_upload si viene de live o audio para que la app pueda hablarlo
old_ret = 'return {"reply": out, "tools": [kind, "nube:" + LAST_MODEL[0]], "file": fp}'
new_ret = '''
    # Generar audio TTS si es audio para respuesta por voz directa
    audio_url = None
    try:
        sp_res = subprocess.run(["edge-tts", "--text", out[:300], "--voice", "es-MX-JorgeNeural", "--write-media", fp + ".mp3"], capture_output=True, timeout=10)
        if sp_res.returncode == 0:
            audio_url = "/files/" + os.path.basename(fp) + ".mp3"
    except Exception:
        pass
    return {"reply": out, "tools": [kind, "nube:" + LAST_MODEL[0]], "file": fp, "audio_url": audio_url}
'''

if old_ret in code:
    code = code.replace(old_ret, new_ret)
    with open('/data/data/com.termux/files/home/waix/bin/waix-api.py', 'w') as f:
        f.write(code)
    print("Parche aplicado exitosamente")
else:
    print("No se encontró el punto de retorno exacto")
