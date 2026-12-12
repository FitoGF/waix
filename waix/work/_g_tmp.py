
import json,os,time
h=os.path.expanduser('~')
m=json.load(open(h+'/.waix/entrenamiento/progreso.json'))['maestria_waixos']
e=m['historial'][-1]; print(time.strftime('%d/%m %H:%M',time.localtime(e['t'])),e['ok'],e['det'][:250])
