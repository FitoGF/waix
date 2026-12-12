import os
import json
import time


def permiso(slug, ok_dir):
    filename = f"ok_implementar_{slug}"
    filepath = os.path.join(ok_dir, filename)
    return os.path.exists(filepath)


def al_terminar(proyecto, proyecto_dir, ok_dir, impl):
    if proyecto['estado'] == 'propuesto' and proyecto.get('destino'):
        return impl.implementar(proyecto['slug'], proyecto_dir, proyecto['destino'], ok_dir)
    return None


def registrar(log_path, slug, resultado):
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'evento': 'implementar', 'slug': slug, 'resultado': resultado, 't': time.time()}, ensure_ascii=False) + '\n')


def despues(proyecto, proyecto_dir, ok_dir, impl, log_path):
    try:
        r = al_terminar(proyecto, proyecto_dir, ok_dir, impl)
        if r is not None:
            registrar(log_path, proyecto['slug'], r)
        return r
    except Exception as e:
        registrar(log_path, proyecto['slug'], f"error: {e}")
        return 'error'
