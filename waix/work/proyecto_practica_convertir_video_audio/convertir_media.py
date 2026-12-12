def convertir_media(entrada, salida):
    if not entrada.endswith('.mkv') and not entrada.endswith('.avi'):
        return "La extensión del archivo no es válida: .mkv o .avi."
    
    # Convertir el video al formato mkv con ffmpeg
    try:
        os.system(f"ffmpeg -i {entrada} -c:v libvpx -b:v 1M {saldas}.mkv")
        return "El video ha sido convertido y guardado como mkv."
    except Exception as e:
        return f"Error: {e}"


import subprocess
import os

def convertir(entrada, salida):
    if not os.path.exists(entrada):
        raise FileNotFoundError(f"El archivo de entrada no existe: {entrada}")
    
    ext = os.path.splitext(salida)[1].lower()
    
    video_formats = {'.mkv', '.avi', '.webm'}
    audio_formats = {'.mp3', '.ogg', '.flac', '.m4a'}
    
    if ext not in video_formats and ext not in audio_formats:
        raise ValueError(f"Formato de salida no soportado: {ext}")
    
    cmd = ['ffmpeg', '-y', '-i', entrada]
    
    if ext in video_formats:
        if ext == '.webm':
            cmd.extend(['-c:v', 'libvpx', '-c:a', 'libopus'])
        elif ext == '.mkv':
            cmd.extend(['-c:v', 'libx264', '-c:a', 'aac'])
        elif ext == '.avi':
            cmd.extend(['-c:v', 'libxvid', '-c:a', 'libmp3lame'])
    else:
        cmd.append('-vn')
        if ext == '.mp3':
            cmd.extend(['-c:a', 'libmp3lame'])
        elif ext == '.ogg':
            cmd.extend(['-c:a', 'libvorbis'])
        elif ext == '.flac':
            cmd.extend(['-c:a', 'flac'])
        elif ext == '.m4a':
            cmd.extend(['-c:a', 'aac'])
    
    cmd.append(salida)
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        raise RuntimeError(f"Error en ffmpeg: {result.stderr}")
    
    return True
