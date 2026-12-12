# EJEMPLO RESUELTO (análogo, no es el paso 3 de errores_limpios): objeto ayudante que redirige
# las rutas de errores a una carpeta de prueba y reusa las funciones reales de consulta.
import sys, os, json, re, types
sys.path.insert(0, os.path.expanduser('~/waix/bin'))  # 1) ANTES del import: consulta vive en ~/waix/bin
import consulta

def registrar(err, lang, C):
    """Como _aprender_error, pero más chico: todo lo hace con C (el ayudante)."""
    ruta = C.ruta_err(lang)
    if C.error_pista(err, ruta): return False      # ya estaba
    n = C.nombre_error(err)
    return C.agregar_error(dict(pattern=re.escape(n), cause=n, fix='definir ' + n + ' antes de usarlo'), ruta)

def probar_js(d):
    gen, js = os.path.join(d, 'errores.json'), os.path.join(d, 'errores_js.json')
    for r in (gen, js): json.dump([], open(r, 'w'))  # 2) listas JSON vacías
    C = types.SimpleNamespace(                        # 3) el ayudante: ruta_err propia + funciones reales
        ruta_err=lambda lang: js if lang == 'javascript' else gen,
        error_pista=consulta.error_pista, nombre_error=consulta.nombre_error, agregar_error=consulta.agregar_error)
    registrar("NameError: name 'total' is not defined", 'python', C)   # 4) argumentos en su orden
    return (len(json.load(open(js))), len(json.load(open(gen))))        # 5) cuento con len(json.load(...))

if __name__ == '__main__':
    os.makedirs('t_ej', exist_ok=True); print(probar_js('t_ej'))  # -> (0, 1)
