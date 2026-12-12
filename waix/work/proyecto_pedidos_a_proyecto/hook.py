import proyectos
from tareas import es_tarea
if "colmena" not in low:
    if es_tarea(text):
        return {"reply": proyectos.respuesta_pedido(text), "tools": notes}
    return {"reply": local_chat(text), "tools": notes}
