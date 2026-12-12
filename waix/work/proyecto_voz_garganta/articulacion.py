def punto_articulacion(letra: str) -> str:
    """Devuelve el punto de articulación de una letra."""
    letra = letra.lower()
    grupos = {
        'labios': 'mpb',
        'dientes': 'ftd',
        'alveolos': 'snlr',
        'paladar': 'ñy',
        'velo': 'kgj',
        'vocal': 'aeiou',
        'muda': 'h',
    }
    for grupo, letras in grupos.items():
        if letra in letras:
            return grupo
    raise ValueError(f"Letra no reconocida: {letra}")


# Test cases
if __name__ == "__main__":
    pruebas = [
        ('m', 'labios'), ('p', 'labios'), ('b', 'labios'),
        ('f', 'dientes'), ('t', 'dientes'), ('d', 'dientes'),
        ('s', 'alveolos'), ('n', 'alveolos'), ('l', 'alveolos'), ('r', 'alveolos'),
        ('ñ', 'paladar'), ('y', 'paladar'),
        ('k', 'velo'), ('g', 'velo'), ('j', 'velo'),
        ('a', 'vocal'), ('e', 'vocal'), ('i', 'vocal'), ('o', 'vocal'), ('u', 'vocal'),
        ('h', 'muda'),
    ]
    for letra, esperado in pruebas:
        resultado = punto_articulacion(letra)
        assert resultado == esperado, f"{letra}: esperado {esperado}, got {resultado}"
    print("Todas las pruebas pasaron.")
