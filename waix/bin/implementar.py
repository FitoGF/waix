from datetime import datetime
import time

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

def respaldar(destino, sello='impl'):
    """
    Si destino existe, crea una copia de seguridad con nombre destino + '.bak-' + sello + '_' + timestamp.
    Si el nombre ya existe, agrega _1, _2, etc. hasta encontrar uno libre.
    Devuelve la ruta de la copia. Si destino no existe, devuelve None.
    """
    if not os.path.exists(destino):
        return None
    
    timestamp = time.strftime('%Y%m%d%H%M%S')
    base_bak = f"{destino}.bak-{sello}_{timestamp}"
    bak_path = base_bak
    contador = 1
    
    while os.path.exists(bak_path):
        bak_path = f"{base_bak}_{contador}"
        contador += 1
    
    shutil.copy2(destino, bak_path)
    return bak_path


import os
import shutil
import py_compile


def revertir(respaldos):
    """
    Revierte los cambios aplicados usando la lista de respaldos.
    respaldos: lista de tuplas (destino, bak).
    - Si bak no es None: copia bak sobre destino (conservando bak).
    - Si bak es None: el archivo era nuevo, se elimina destino si existe.
    """
    for destino, bak in reversed(respaldos):
        if bak is not None:
            if os.path.exists(bak):
                shutil.copy2(bak, destino)
        else:
            if os.path.exists(destino):
                os.remove(destino)


def aplicar(plan_list, verificar, sello):
    respaldos = []
    try:
        for origen, destino in plan_list:
            bak = respaldar(destino, sello)
            respaldos.append((destino, bak))
            shutil.copy2(origen, destino)
        if verificar():
            return True
        revertir(respaldos)
        return False
    except Exception:
        revertir(respaldos)
        return False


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
