from datetime import datetime

import os
import shutil
import py_compile


def plan(proyecto_dir, destinos):
    """
    Devuelve una lista de tuplas (origen, destino) para los archivos que terminan en '.ultimo_aprobado'.
    """
    plan_list = []
    for destino in destinos:
        nombre_destino = os.path.basename(destino)
        origen = os.path.join(proyecto_dir, nombre_destino + ".ultimo_aprobado")
        if os.path.exists(origen):
            plan_list.append((origen, destino))
    return plan_list


def respaldar(destino):
    """
    Si destino existe, crea una copia de seguridad con extensión .bak y devuelve la ruta.
    Si no existe, devuelve None.
    """
    if os.path.exists(destino):
        bak = destino + ".bak"
        shutil.copy2(destino, bak)
        return bak
    return None


def aplicar(plan_list, verificar, sello):
    """
    Aplica el plan: respalda, copia, verifica.
    Si verificar() falla, revierte los cambios y devuelve False.
    Si todo sale bien, limpia los .bak y devuelve True.
    """
    respaldos = []  # size guard
    for origen,destino in plan_list:
        if os.path.exists(destino) and os.path.getsize(origen)<os.path.getsize(destino)/2:
            return False
    for origen, destino in plan_list:
        bak = respaldar(destino)
        respaldos.append((destino, bak))
        shutil.copy2(origen, destino)
    
    if not verificar():
        for destino, bak in respaldos:
            if bak is not None and os.path.exists(bak):
                shutil.copy2(bak, destino)
                os.remove(bak)
            elif bak is None and os.path.exists(destino):
                os.remove(destino)
                dir_destino = os.path.dirname(destino)
                if dir_destino:
                    try:
                        os.rmdir(dir_destino)
                    except OSError:
                        pass
        return False
    
    for destino, bak in respaldos:
        if bak is not None and os.path.exists(bak):
            os.remove(bak)
    
    return True


def compila(destinos):
    """
    Devuelve True si todos los archivos .py de la lista compilan con py_compile.
    Los archivos que no son .py se ignoran.
    Si la lista está vacía, devuelve True.
    """
    for ruta in destinos:
        if ruta.endswith('.py'):
            try:
                py_compile.compile(ruta, doraise=True)
            except py_compile.PyCompileError:
                return False
    return True


def implementar(slug, proyecto_dir, destinos, ok_dir, verificar=None):
    """
    Implementa el proyecto si hay permiso.
    - Si no existe ok_dir/ok_implementar_<slug>: escribe propuesta_implementar.md y devuelve 'propuesta'.
    - Si existe: aplica el plan (verificando con compila(destinos) por defecto);
      si sale bien, borra el archivo de permiso y devuelve 'aplicado'; si falla, devuelve 'revertido'.
    """
    permiso_path = os.path.join(ok_dir, f"ok_implementar_{slug}")

    # Generar plan
    plan_list = plan(proyecto_dir, destinos)

    # Si no hay permiso, escribir propuesta
    if not os.path.exists(permiso_path):
        propuesta_path = os.path.join(proyecto_dir, "propuesta_implementar.md")
        with open(propuesta_path, 'w', encoding='utf-8') as f:
            f.write(f"# Propuesta de implementación: {slug}\n\n")
            f.write("## Plan de archivos:\n")
            for origen, destino in plan_list:
                f.write(f"- {os.path.basename(origen)} -> {destino}\n")
            f.write("\n## Verificación:\n")
            f.write("Se verificará que los archivos .py compilen correctamente.\n")
        return 'propuesta'

    # Si hay permiso, aplicar
    if verificar is None:
        verificar = lambda: compila(destinos)

    exito = aplicar(plan_list, verificar, f"impl_{slug}")

    if exito:
        # Borrar archivo de permiso
        if os.path.exists(permiso_path):
            os.remove(permiso_path)
        return 'aplicado'
    else:
        return 'revertido'
