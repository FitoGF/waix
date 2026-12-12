import subprocess
import os
import time
import tempfile

def decir(texto, salida, voz='es-419', velocidad=155):
    if salida.endswith('.ogg'):
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            tmp_wav = tmp.name
        try:
            subprocess.run(['espeak-ng', '-v', voz, '-s', str(velocidad), '-w', tmp_wav, texto], check=True)
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp_wav, '-c:a', 'libopus', '-b:a', '24k', salida], check=True)
        finally:
            if os.path.exists(tmp_wav):
                os.remove(tmp_wav)
    else:
        subprocess.run(['espeak-ng', '-v', voz, '-s', str(velocidad), '-w', salida, texto], check=True)
    return salida

def a_medios(texto, ext='wav'):
    medios_dir = os.path.expanduser('~/waix/work/medios')
    os.makedirs(medios_dir, exist_ok=True)
    nombre = f'voz_{int(time.time() * 1000)}.{ext}'
    ruta = os.path.join(medios_dir, nombre)
    decir(texto, ruta)
    return ruta
