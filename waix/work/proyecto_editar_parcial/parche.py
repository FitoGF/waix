import py_compile
import subprocess
import os

def reemplazar_bloque(ruta, viejo, nuevo):
    try:
        with open(ruta, 'rb') as f:
            contenido = f.read()
    except Exception:
        return False

    if isinstance(viejo, str):
        viejo = viejo.encode('utf-8')
    if isinstance(nuevo, str):
        nuevo = nuevo.encode('utf-8')

    count = contenido.count(viejo)
    if count != 1:
        return False

    nuevo_contenido = contenido.replace(viejo, nuevo, 1)
    
    # Verificar tamaño: si el nuevo es más de un 10% más chico que el original, rechazar
    if len(nuevo_contenido) < 0.9 * len(contenido):
        return False

    try:
        with open(ruta, 'wb') as f:
            f.write(nuevo_contenido)
    except Exception:
        return False
        
    # Verificación post-escritura
    if ruta.endswith('.py'):
        try:
            py_compile.compile(ruta, doraise=True)
        except Exception:
            with open(ruta, 'wb') as f:
                f.write(contenido)
            return False
    elif ruta.endswith('.sh'):
        try:
            result = subprocess.run(['bash', '-n', ruta], capture_output=True)
            if result.returncode != 0:
                with open(ruta, 'wb') as f:
                    f.write(contenido)
                return False
        except Exception:
            with open(ruta, 'wb') as f:
                f.write(contenido)
            return False
            
    return True

def insertar_despues(ruta, ancla, texto):
    try:
        with open(ruta, 'rb') as f:
            contenido = f.read()
    except Exception:
        return False

    if isinstance(ancla, str):
        ancla = ancla.encode('utf-8')
    if isinstance(texto, str):
        texto = texto.encode('utf-8')

    count = contenido.count(ancla)
    if count != 1:
        return False

    pos = contenido.index(ancla) + len(ancla)
    nuevo_contenido = contenido[:pos] + texto + contenido[pos:]

    # Verificar tamaño: si el nuevo es más de un 10% más chico que el original, rechazar
    if len(nuevo_contenido) < 0.9 * len(contenido):
        return False

    try:
        with open(ruta, 'wb') as f:
            f.write(nuevo_contenido)
    except Exception:
        return False

    # Verificación post-escritura
    if ruta.endswith('.py'):
        try:
            py_compile.compile(ruta, doraise=True)
        except Exception:
            with open(ruta, 'wb') as f:
                f.write(contenido)
            return False
    elif ruta.endswith('.sh'):
        try:
            result = subprocess.run(['bash', '-n', ruta], capture_output=True)
            if result.returncode != 0:
                with open(ruta, 'wb') as f:
                    f.write(contenido)
                return False
        except Exception:
            with open(ruta, 'wb') as f:
                f.write(contenido)
            return False

    return True
