import json
import os
import py_compile
import importlib.util

def registrar(nombre, archivo, ruta='modulos.json'):
    data = {}
    if os.path.exists(ruta):
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError):
            data = {}
    
    if not isinstance(data, dict):
        data = {}
        
    if nombre in data:
        return False
        
    data[nombre] = {'archivo': archivo}
    
    try:
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except IOError:
        return False
        
    return True

def listar(ruta='modulos.json'):
    if not os.path.exists(ruta):
        return []
        
    try:
        with open(ruta, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError):
        return []
        
    if not isinstance(data, dict):
        return []
        
    return sorted(data.keys())

def compila(archivo):
    try:
        py_compile.compile(archivo, doraise=True)
        return True
    except Exception:
        return False

def registrar_seguro(nombre, archivo, ruta='modulos.json'):
    if compila(archivo):
        return registrar(nombre, archivo, ruta)
    else:
        return False

def cargar(nombre, ruta='modulos.json'):
    if not os.path.exists(ruta):
        return None
        
    try:
        with open(ruta, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError):
        return None
        
    if not isinstance(data, dict):
        return None
        
    if nombre not in data:
        return None
        
    archivo = data[nombre].get('archivo')
    if not archivo or not os.path.exists(archivo):
        return None
        
    try:
        spec = importlib.util.spec_from_file_location(nombre, archivo)
        if spec is None:
            return None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    except Exception:
        return None

def llamar(nombre, funcion, *args, ruta='modulos.json'):
    module = cargar(nombre, ruta)
    if module is None:
        return None
    func = getattr(module, funcion, None)
    if func is None or not callable(func):
        return None
    try:
        return func(*args)
    except Exception:
        return None

def quitar(nombre, ruta='modulos.json'):
    if not os.path.exists(ruta):
        return False
        
    try:
        with open(ruta, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError):
        return False
        
    if not isinstance(data, dict):
        return False
        
    if nombre not in data:
        return False
        
    del data[nombre]
    
    try:
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except IOError:
        return False
        
    return True
