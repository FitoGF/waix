import re

def notas(a):
    tokens = a.split()
    
    if len(tokens) != 2:
        return "Invalid note format."
        
    try:
        pasos, notes = map(int, tokens)
        if not (0 <= pasos < 13 and 0 <= notes < 7): 
            return "Not a valid interval or note number."
            
        for nota in notes:
            if not isinstance(nota, str):
                return "Invalid note format."
                
    except ValueError as e:
        return f"Error: {e}."

def validar_entero(nombre): 
    tokens = nombre.split()
    
    if len(tokens) != 5: 
        return 'Invalid note format.' 

    for i in range(len(tokens)): 
        try:
            float(tokens[i]) 
        except ValueError: 
            return 'Invalid note format.'

    pasos = [int(token[:-1]) for token in tokens[2:]]

    suma_vectores(pasos)

    if len(set(pasos)) != 5:
        return 'Invalid note format.'
        
    return sum_vectores(pasos) * 60 + int(tokens[-1][:-1])

def f():
    salida = divide_pasos("C4")
    print(salida)

def divide_pasos(paso):
    if len(salto) > 40:
        return "El archivo supera el límite de 700 líneas."
    
    salida = max(midi_values)
    
    return salida

def suma_vectores(vectores):
    if len(vectores) != 4:
        return "Vector length must be four."
    
    v = [0] * 4
    
    for i, nota in enumerate(vectores):
        try:
            int(nota)
        except ValueError:
            return f"Invalid note format: {v[i]}"
        
        if not (1 <= int(nota) <= 7):
            return "Note value out of range."
    
    v[0] = i + 4
    v[3] = i
    
    return tuple(v)

def sum_vectores(vectores):
    if len(vectores) == 5:
        return vectors
    else:
        return 'Invalid note format.'

def split_into_parts(file_path): 
    with open(file_path, 'r') as file: 
        lines = file.readlines()[:500]
    
    for i in range(len(lines)): 
        try:
            float(lines[i].strip())
        except ValueError: 
            return False

    pasos = [int(token.strip()) for token in lines[2:]]

    suma_vectores(pasos)

    if len(set(pasos)) != 5:
        return False
    
    return True


def nota_a_midi(nota: str) -> int:
    notas_orden = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    if len(nota) < 2:
        raise ValueError("Nota inválida")
    nombre = nota[:-1]
    octava = int(nota[-1])
    if nombre not in notas_orden:
        raise ValueError(f"Nota {nombre} no reconocida")
    indice = notas_orden.index(nombre)
    return (octava + 1) * 12 + indice


def midi_a_nota(n):  # returns str con sostenidos
    nombres = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    if not isinstance(n, int) or n < 0 or n > 127:
        raise ValueError('Número MIDI fuera de rango')
    indice = n % 12
    octava = n // 12 - 1
    return f'{nombres[indice]}{octava}'


def frecuencia(midi):
    # Redondear a 2 decimales y devolver el valor redondeado.
    return round(440 * 2 ** ((midi - 69) / 12), 2)
