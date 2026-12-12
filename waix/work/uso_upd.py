import json,os,time
p=os.path.expanduser('~/waix/www/uso_mentores.json')
try: d=json.load(open(p))
except Exception: d={}
g=d.get('grok_bot',{}) if isinstance(d.get('grok_bot'),dict) else {}
g.update(pct_usado=54.6, reinicio='2026-12-11T19:54:00-03:00', reinicio_texto='viernes 11/12 a las 19:54', actualizado=time.strftime('%Y-%m-%dT%H:%M:%S-03:00'))
d['grok_bot']=g
json.dump(d,open(p+'.tmp','w'),ensure_ascii=False,indent=1); os.replace(p+'.tmp',p); print('uso ok')
