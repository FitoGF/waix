from random import choice

import random

import os


from random import choice, randint

def tablero_inicial(): 
    # Returns list[str] with 'b' for black and '.' for white, starting from index [0][0]
    return ['\'.'] + ['\'.']*(8-1)

def elegir_fila_coluna(tablero):
    fila = randint(0, len(tablero) - 1)
    col = randint(0, len(tablero[0]) - 1)
    while (tablero[fila+col] == 'b') or (tablero[fila+col] == 'n'):
        if tablero[fila+col] == 'b':
            fila += 1
        else:
            col -= 1
    return [fila, col]

def juego_damas():
    tablero = tablero_inicial()
    for i in range(8):
        print(f'{i} ', end='')
        fila_coluna = elegir_fila_coluna(tablero)
        for j in range(len(fila_coluna)):
            if (j % 2 == 0) and (tablero[fila_coluna[j]] != 'b'):
                tablero[fila_coluna[j]] = '.'
            else:
                tablero[fila_coluna[j]] = 'b'
    print()
    return ''.join(tablero)
