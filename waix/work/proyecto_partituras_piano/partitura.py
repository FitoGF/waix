from notas import midi_a_nota
from notas import notas
from notas import validar_entero as entrada_valida
from notas import validar_entero, split_into_parts
from notas import validar_entero as f
from notas import notas, validar_entero
from notas import validar_entero, divide_pasos, suma_vectores, sum_vectores, split_into_parts
from notas import validar_entero, nota_a_midi
from notas import validar_entero, f, divide_pasos, suma_vectores, sum_vectores, split_into_parts, nota_a_midi
from notas import nota_a_midi, validar_entero
from notas import validar_entero, f, divide_pasos, suma_vectores, sum_vectores, split_into_parts
# parteitura.py - Define, en el archivo top level y con sus nombres exactos, las funciones necesarias.
import os

def validar_entero(n):
    try:
        n = int(n)
        return True, n
    except ValueError:
        return False, None

def leer_partitura(texto):
    resultado = []
    for token in texto.split():
        nota_str, dur_str = token.split('/')
        dur = int(dur_str)
        if nota_str == 'R':
            resultado.append({'nota': None, 'dur': dur})
        else:
            resultado.append({'nota': nota_a_midi(nota_str), 'dur': dur})
    return resultado


def escribir_partitura(lista):
    if not lista:
        return ''
    tokens = []
    for item in lista:
        nota = item['nota']
        dur = item['dur']
        if nota is None:
            nombre = 'R'
        else:
            nombre = midi_a_nota(nota)
        tokens.append(f"{nombre}/{dur}")
    return ' '.join(tokens)
