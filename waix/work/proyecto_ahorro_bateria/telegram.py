def main():
    a = sys.argv[1:]
    
    # Comprueba si hay un modo de ahorro activado (señalando 30 segundos)
    if "--ahorro" in a:
        c = load_cfg()
        
        time.sleep(30)  # Espera más tiempo entre consultas
        print(c["code"])  # Imprime el código del usuario
        
    else: 
        print("No se ha seleccionado un modo de ahorrar")
