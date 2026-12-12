import datetime
import platform
import sys

def main():
    print("=== Waix: Demostración de Autoprogramación ===")
    print(f"Hora local: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Host / OS : {platform.node()} ({platform.system()} {platform.machine()})")
    print(f"Python    : {sys.version.split()[0]}")
    print("Estado    : Código generado, guardado y ejecutado en el teléfono.")

if __name__ == '__main__':
    main()
