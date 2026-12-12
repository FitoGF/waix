def plan(proyecto_dir, destinos):
    if not os.path.exists(os.path.join(proyecto_dir, '.ultimo_aprobado')):
        return None

    for archivo in os.listdir(os.path.join(proyecto_dir, '.ultimo_aprobado')):
        if archivo.endswith('.txt'):
            destino = os.path.splitext(archivo)[0] + '_bak-' + str(uuid.uuid4()).replace('-', '')
            shutil.copyfile(os.path.join(proyecto_dir, archivo), os.path.join(destino, archivo))
    return destinos

def aplicar(plan, verificar, sello=None):
    if not plan:
        raise ValueError("Plan no encontrado")

    for proyecto in plan:
        if verificar(proyecto) and os.path.exists(os.path.join(proyecto, 'waix.yaml')):
            shutil.copytree(os.path.join(proyecto_dir, '.ultimo_aprobado'), os.path.join(proyecto_dir, proyecto))
            break

def obtener_destino(destinos):
    return max(range(len(destinos)), key=lambda x: destinos[x])

if __name__ == "__main__":
    proyecto_dir = '/path/to/projeto_usar_diccionario'
    destino = obtener_destino([x.destino for x in os.listdir(proyecto_dir)])
    
    plan_proyecto = plan(proyecto_dir, [os.path.join(proyecto_dir, archivo) for archivo in os.listdir(os.path.join(proyecto_dir, '.ultimo_aprobado')) if archivo.endswith('.txt')])
    
    aplicar(plan_proyecto, verificar=True)
