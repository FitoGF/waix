import os
import shutil

proyecto_dir = Path.home() / "waix" / "work" / "proyecto_aprender_del_error"

# Buscar archivos .ultimo_aprobado
for archivo in proyecto_dir.rglob("*.ultimo_aprobado"):
    print(f"Encontrado: {archivo}")
    # Leer el archivo para ver su destino
    contenido = archivo.read_text()
    print(f"Contenido: {contenido[:200]}")
