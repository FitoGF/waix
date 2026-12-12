import subprocess

def extraer_audio(video_path):
    try:
        # Ejecuta ffmpeg con el argumento -vn y guarda el resultado en salida.mp3
        output = subprocess.run(["ffmpeg", "-i", video_path, "-vn", "output.mp3"], check=True, timeout=180)
        
        if not output[0]:
            raise Exception("Error: El proceso de ffmpeg no se ejecutó correctamente.")
    
    except Exception as e:
        print(f"Error: {e}")
        return None

    return "output.mp3"
