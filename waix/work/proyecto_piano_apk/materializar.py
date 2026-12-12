import os

def main():
    destino = os.path.expanduser('~/waix/piano-apk-src')
    
    esqueleto.crear(destino)
    
    ruta_gradle = os.path.join(destino, 'app', 'build.gradle')

    with open(ruta_gradle, 'r', encoding='utf-8') as f:
        contenido = f.read()

    if 'applicationId "com.waix.piano"' not in contenido:
        raise ValueError("Falta applicationId com.waix.piano")

    if 'com.waix.body' in contenido:
        raise ValueError("Contiene com.waix.body prohibido")
    
    print("OK")

if __name__ == '__main__':
    main()
