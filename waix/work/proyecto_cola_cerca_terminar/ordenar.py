from avance import fraccion


def ordenar_cola(proyectos) -> list[str]:
    def clave_orden(proyecto):
        pasos = proyecto.get('pasos', [])
        f = fraccion(pasos)
        pendientes = sum(1 for p in pasos if p.get('estado') == 'pendiente')
        slug = proyecto.get('slug', '')
        return (-f, pendientes, slug)

    ordenados = sorted(proyectos, key=clave_orden)
    return [p['slug'] for p in ordenados]
