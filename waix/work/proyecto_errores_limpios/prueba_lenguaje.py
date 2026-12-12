import json
import os
import types
import sys

sys.path.insert(0, os.path.expanduser('~/waix/bin'))
import consulta
import propuesta_aprender_error

def probar(d):
    ruta_general = os.path.join(d, 'errores.json')
    ruta_bash = os.path.join(d, 'errores_bash.json')
    
    with open(ruta_general, 'w', encoding='utf-8') as f:
        json.dump([], f)
    with open(ruta_bash, 'w', encoding='utf-8') as f:
        json.dump([], f)
    
    def ruta_err(lang):
        if lang == 'bash':
            return ruta_bash
        return ruta_general
    
    C = types.SimpleNamespace(
        ruta_err=ruta_err,
        error_pista=consulta.error_pista,
        nombre_error=consulta.nombre_error,
        agregar_error=consulta.agregar_error
    )
    
    err = '/x/sandbox/s.sh: line 2: foo: command not found'
    code = 'foo'
    lang = 'bash'
    
    propuesta_aprender_error._aprender_error(err, code, lang, C)
    
    with open(ruta_bash, 'r', encoding='utf-8') as f:
        n_bash = len(json.load(f))
    with open(ruta_general, 'r', encoding='utf-8') as f:
        n_general = len(json.load(f))
        
    return (n_bash, n_general)
