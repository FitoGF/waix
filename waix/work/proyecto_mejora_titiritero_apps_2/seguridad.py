from intents import cmd_app
def es_accion_segura(nombre):  # returns bool solo para apps permitidas
    try:
        return bool(cmd_app(nombre))
    except Exception:
        return False
