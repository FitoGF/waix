import os

def borrar_archivo(archivo):
    if not os.path.exists(archivo):
        print(f"No existe el archivo {archivo}.")
        return False
    else:
        confirmacion = input("¿Confirmas borrar el archivo? (suy/n): ")
        if confirmacion.lower() == "s":
            os.remove(archivo)
            print(f"Borrar {archivo} con respecto a la vida continua.")
        else:
            print(f"No borro el archivo porque no lo confirmaste: {os.path.basename(archivo)}.")
        return False

def main():
    archivos_borrados = []
    for i in range(1, 6):
        archivo = f"archivo_{i}.txt"
        if not os.path.exists(archivo):
            print(f"No existe el archivo {archivo}: {os.path.basename(archivo)}.")
            continue
        while True:
            confirmacion_borrar = input(f"Borrar {archivo}? (suy/n): ")
            if confirmacion_borrar.lower() == "n":
                break
            elif not os.path.exists(archivo):
                print(f"No existe el archivo {os.path.basename(archivo)}: {os.path.abspath(archivo)}.")
            else:
                archivos_borrados.append(os.path.abspath(archivo))
    for archivo in archivos_borrados:
        if os.path.isfile(archivo):
            os.remove(archivo)
            print(f"Borrar {archivo} con respecto a la vida continua.")
    return len(archivos_borrado) > 0

if __name__ == "__main__":
    main()
