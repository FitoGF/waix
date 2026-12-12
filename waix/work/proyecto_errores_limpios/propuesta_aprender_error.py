import py_compile

import os
import re
import shutil
import sys

# Paso 1: Copia de seguridad
src = os.path.expanduser('~/waix/bin/entreno_local.py')
dst = os.path.expanduser('~/waix/bin/entreno_local.py.bak-propuesta')
if os.path.exists(src) and not os.path.exists(dst):
    shutil.copy2(src, dst)

# Paso 2: Definición de la función propuesta
def _aprender_error(err, code, lang, C=None):
    if C is None:
        try:
            import consulta as C
        except ImportError:
            return False

    ruta = C.ruta_err(lang)

    if not err.strip() or C.error_pista(err, ruta):
        return False

    n = C.nombre_error(err)
    if not n:
        last_line = err.strip().splitlines()[-1]
        # Buscar ': line N:'
        match = re.search(r': line \d+:', last_line)
        if match:
            n = last_line[match.end():].strip()
        else:
            # Buscar el último ': ' que siga a una ruta
            # Simplificación: tomar lo que hay después del último ': ' si parece un error
            # La instrucción dice: "text before ': line N:' or up to the last ': ' that follows a path"
            # Intentamos extraer el mensaje real
            # Si no hay ': line N:', buscamos el último ': '
            idx = last_line.rfind(': ')
            if idx != -1:
                n = last_line[idx+2:].strip()
            else:
                n = last_line.strip()

    if not n or '/' in n or 'sandbox' in n:
        return False

    return C.agregar_error(
        dict(
            pattern=re.escape(n),
            cause=n[:120],
            fix='Se resolvió cambiando el código; ejemplo: ' + code.strip()[:120]
        ),
        ruta
    )
