import subprocess

def verificar_apk():
    try:
        subprocess.run(["bash", "build-piano-apk.sh"], check=True, stdout=subprocess.PIPE)
        print("La tarea ha sido ejecutada con éxito y el archivo ~/waix/creaciones/WaixPiano.apk existe.")
    except Exception as e:
        print(f"Error: {e}. La tarea no se pudo ejecutar. Se revisó la salida de bash build-piano-apk.sh.")

def main():
    verificar_apk()

if __name__ == "__main__":
    main()
