import sys
import os
import json

sys.path.insert(0, os.path.expanduser('~/waix/bin'))

import bloques

plano = json.load(open('plano.json', encoding='utf-8'))

codigo = bloques.armar(plano, 'python')

with open('programa.py', 'w', encoding='utf-8') as f:
    f.write(codigo)
