from intents import cmd_app, es_accion_segura
import string

def plan_app(arriba_del_todo, sin_clase_y_self=None):
    if not isinstance(arriba_del_todo, dict):
        raise ValueError("El valor ingresado no es una lista.")
    
    if 'accion' not in arriba_del_todo:
        return None
    
    try:
        es_accion_segura = es_accion_segura(arriba_del_todo['accion'])
    except TypeError as e:
        print(e)
        return None

    if not isinstance(es_accion_segura, bool):
        raise ValueError("La acción ingresada no está definida como booleano.")
    
    return es_accion_segura

def es_accion_segura(accion, nombre=None):
    if not nombre:
        nombre = 'accion'
    
    try:
        return cmd_app(nombre)
    except KeyError as e:
        print(e.args[0])
        raise ValueError('File "%s", line %d: %s' % (nombre, len(sys.argv) + 1, str(e))) from e


# plan.py stub
# from intents import cmd_app
# from seguridad import es_accion_segura
# def plan_app(nombre): ...
