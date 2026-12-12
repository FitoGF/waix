
import sys,os,time
sys.path.insert(0,os.path.expanduser('~/waix/bin'))
import proyectos as P
for p in P.listar():
    for q in p['pasos']:
        if q['estado']=='pendiente' and p.get('estado')=='activo':
            print(p['slug'],q['id'],'ciclo',q.get('fallos_ciclo'),q.get('estado_pausa') or '', 'ult_h',round((time.time()-p.get('ult_t',0))/3600,1)); break
