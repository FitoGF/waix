def espera(racha):
    if racha < 3:
        return 0
    return min(2 ** (racha // 3), 8)

def elegir(proyectos, n_sesion):
    candidatos = []
    for p in proyectos:
        e = espera(p['racha'])
        if (n_sesion - p['ult_sesion']) > e:
            candidatos.append(p)
    
    if not candidatos:
        # Todos esperan: devolver el de menor espera restante
        # espera restante = espera(racha) - (n_sesion - ult_sesion)
        # Menor espera restante significa que se desbloquea antes
        # Pero el pedido dice: "devuelve el de menor espera restante"
        # Si todos esperan, ninguno está disponible. El pedido dice devolver el de menor espera restante.
        # Espera restante = espera(racha) - (n_sesion - ult_sesion)
        # Menor espera restante = el que se libera antes
        # Pero si todos esperan, ¿cuál devolver? El de menor espera restante.
        # Calculamos la espera restante para cada uno y elegimos el mínimo.
        # Si hay empate, ¿qué criterio? El pedido no especifica para este caso, pero podemos usar prioridad o ult_sesion.
        # Usaremos prioridad (menor prioridad primero) y luego ult_sesion (menor ult_sesion primero) como desempate.
        
        def clave_espera_restante(p):
            e = espera(p['racha'])
            restante = e - (n_sesion - p['ult_sesion'])
            # Menor espera restante primero
            # A igualdad, menor prioridad primero
            # A igualdad, menor ult_sesion primero
            return (restante, p['prioridad'], p['ult_sesion'])
        
        return min(proyectos, key=clave_espera_restante)['slug']
    
    # Elegir el de menor prioridad (a igualdad, menor ult_sesion)
    def clave_eleccion(p):
        return (p['prioridad'], p['ult_sesion'])
    
    return min(candidatos, key=clave_eleccion)['slug']
