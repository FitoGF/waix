import json
import os
import shutil
import subprocess
import sys

def detectar(nombres):
    return {n: shutil.which(n) for n in nombres}

def ejecutar(lang, codigo, timeout=10):
    if lang == 'python':
        cmd = [sys.executable, '-c', codigo]
    elif lang == 'sh':
        cmd = ['sh', '-c', codigo]
    elif lang == 'node':
        cmd = ['node', '-e', codigo]
    else:
        return {'ok': False, 'out': '', 'err': 'unsupported'}
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return {
            'ok': result.returncode == 0,
            'out': result.stdout.strip(),
            'err': result.stderr.strip()
        }
    except subprocess.TimeoutExpired:
        return {'ok': False, 'out': '', 'err': 'timeout'}
    except Exception as e:
        return {'ok': False, 'out': '', 'err': str(e)}

def registrar(ruta, nombre, archivo, lang='python'):
    data = {}
    if os.path.exists(ruta):
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError):
            data = {}
    
    data[nombre] = {'archivo': archivo, 'lang': lang}
    
    with open(ruta, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return data

def cargar(ruta):
    data = {}
    if os.path.exists(ruta):
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError):
            data = {}
    
    for nombre, info in data.items():
        if 'lang' not in info:
            info['lang'] = 'python'
    
    return data

def elegir(preferidos, disponibles):
    for nombre in preferidos:
        if disponibles.get(nombre):
            return nombre
    return None
