def registrar_sesion(ejercicios, ev):
    ev('sesion', 'inicio')
    ok_count = 0
    for item in ejercicios:
        tarea = item.get('tarea', '')
        ok = item.get('ok', False)
        if ok:
            ok_count += 1
            ev('ejercicio_ok', tarea)
        else:
            ev('ejercicio_fallo', tarea)
    total = len(ejercicios)
    ev('sesion', f'fin {ok_count}/{total} ok')
