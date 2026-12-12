import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))
import trazos, geometria, silueta_geo, medidor
sys.path.insert(0, os.path.expanduser('~/waix/modulos/siluetas'))
import siluetas

def main():
    mods = {'espejo': True, 'escala_cabeza': 1.4}
    siluetas.contorno('dragon', 'e3_dragon.png', mods)

if __name__ == '__main__':
    main()
