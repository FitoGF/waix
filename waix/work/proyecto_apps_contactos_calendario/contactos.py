def buscar_contactos(contactos, q):
    if not q:
        return list(contactos)
    q_lower = q.lower()
    return [
        c for c in contactos
        if q_lower in c.get('name', '').lower() or q_lower in c.get('number', '').lower()
    ]
