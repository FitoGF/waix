import sys; sys.path.insert(0,'/data/data/com.termux/files/home/waix/bin')
import reposo
cap={}
reposo._marcar_ahora=lambda **k: cap.update(k)
reposo._narrar_proyecto('juego_parchis', fase='Resultado: falló / sin paso.', det="salida='FALLA: avanzar(1, 5) esperado 6 (68 casillas en circulo); obtuvo 1' error=''")
print(cap.get('esperado')); print('\n'.join(cap.get('pensamiento') or ['VACIO']))

