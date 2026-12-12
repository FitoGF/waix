import os
import shutil

def instalar_fuentes():
    # Directorios destino
    dest_java_dir = os.path.expanduser("~/waix/piano-apk-src/app/src/main/java/com/waix/piano")
    dest_manifest_dir = os.path.expanduser("~/waix/piano-apk-src/app/src/main")
    
    # Crear directorios si no existen
    os.makedirs(dest_java_dir, exist_ok=True)
    os.makedirs(dest_manifest_dir, exist_ok=True)
    
    # Rutas de origen (asumimos que están en el directorio actual o una ruta relativa conocida del proyecto)
    # Basado en el contexto, las fuentes deben estar disponibles para copiar.
    # Asumo que PianoActivity.java y AndroidManifest.xml están en el directorio actual o en una carpeta 'src'
    # Para robustez, busco en el directorio actual y en subdirectorios comunes.
    
    # Intento 1: Directorio actual
    src_java = "PianoActivity.java"
    src_manifest = "AndroidManifest.xml"
    
    # Si no están en el actual, quizás estén en una carpeta de fuentes del proyecto
    if not os.path.exists(src_java):
        # Buscar en ~/waix/piano-apk-src/src o similar
        possible_src_dirs = [
            os.path.expanduser("~/waix/piano-apk-src/src"),
            os.path.expanduser("~/waix/piano-apk-src"),
            "."
        ]
        found = False
        for d in possible_src_dirs:
            if os.path.exists(os.path.join(d, "PianoActivity.java")):
                src_java = os.path.join(d, "PianoActivity.java")
                found = True
                break
        if not found:
            print("Error: No se encontró PianoActivity.java")
            return False
            
    if not os.path.exists(src_manifest):
        possible_src_dirs = [
            os.path.expanduser("~/waix/piano-apk-src/src"),
            os.path.expanduser("~/waix/piano-apk-src"),
            "."
        ]
        found = False
        for d in possible_src_dirs:
            if os.path.exists(os.path.join(d, "AndroidManifest.xml")):
                src_manifest = os.path.join(d, "AndroidManifest.xml")
                found = True
                break
        if not found:
            print("Error: No se encontró AndroidManifest.xml")
            return False

    # Copiar archivos
    dest_java_path = os.path.join(dest_java_dir, "PianoActivity.java")
    dest_manifest_path = os.path.join(dest_manifest_dir, "AndroidManifest.xml")
    
    try:
        shutil.copy2(src_java, dest_java_path)
        shutil.copy2(src_manifest, dest_manifest_path)
    except Exception as e:
        print(f"Error al copiar archivos: {e}")
        return False

    # Verificar build.gradle
    build_gradle_path = os.path.expanduser("~/waix/piano-apk-src/app/build.gradle")
    if not os.path.exists(build_gradle_path):
        print("Error: build.gradle no encontrado en el destino")
        return False

    with open(build_gradle_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Verificar que tenga com.waix.piano
    if "com.waix.piano" not in content:
        print("Error: build.gradle no contiene com.waix.piano")
        return False
        
    # Verificar que NO tenga com.waix.body
    if "com.waix.body" in content:
        print("Error: build.gradle contiene com.waix.body")
        return False

    print("OK")
    return True

instalar_fuentes()
