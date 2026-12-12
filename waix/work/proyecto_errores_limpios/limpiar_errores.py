import shutil
import json

def limpiar(ruta):
    shutil.copy2(ruta, ruta + '.bak-waix')
    with open(ruta, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    filtrados = []
    eliminados = 0
    for entrada in data:
        patron = entrada.get('pattern', '')
        if 'sandbox' in patron or patron.startswith('/data/'):
            eliminados += 1
        else:
            filtrados.append(entrada)
            
    with open(ruta, 'w', encoding='utf-8') as f:
        json.dump(filtrados, f, ensure_ascii=False, indent=2)
        
    return eliminados
