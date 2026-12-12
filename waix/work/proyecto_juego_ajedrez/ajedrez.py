import random






def tablero_inicial():
    return [
        'rnbqkbnr',
        'pppppppp',
        '........',
        '........',
        '........',
        '........',
        'PPPPPPPP',
        'RNBQKBNR'
    ]


def movs_caballo(f:int,c:int):
    # Define variables for easy access
    g = f + c - 10
    
    if not isinstance(g, int): 
        raise ValueError("Invalid move: column must be between 0 and 7.")
    
    return list(range(0,g+1))
