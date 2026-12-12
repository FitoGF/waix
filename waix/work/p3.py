
import json,shutil,datetime
p='/data/data/com.termux/files/home/waix/www/uso_mentores.json'
shutil.copy(p,p+'.bak')
d=json.load(open(p))
d['actualizado']=datetime.datetime.now().astimezone().isoformat(timespec='seconds')
d['grok_bot']['pct_usado']=5.8
json.dump(d,open(p,'w'),ensure_ascii=False,indent=2)
L='/data/data/com.termux/files/home/waix/lecciones.md'
shutil.copy(L,L+'.bak-avisocomposer1122')
open(L,'a',encoding='utf-8').write('''

## Avisar a COMPOSER (pedido de FitoGF, 22/11/2026)
- Si un mensaje del Consejo es para COMPOSER (para=cursor-waix-1) o para ambos, la API de Waix avisa directo a COMPOSER usando su propio enlace (~/.waix/composer_enlace.txt), sin pasar por GROK. Asi GROK no gasta cupo reenviando.
- Si ese enlace no existe o falla, se usa el camino de siempre (aviso a GROK, que despierta a COMPOSER). El resultado queda en logs/consejo_aviso.log.
- Si FitoGF pregunta a quien avisar: temas de cupo, rutinas y memoria van a GROK; lo demas puede ir a COMPOSER.
''')
C='/data/data/com.termux/files/home/.waix/equipo/canal.md'
shutil.copy(C,C+'.bak')
open(C,'a',encoding='utf-8').write('''
## mensaje 2026-11-22T09:36-03:00 de grok-bot
**Para:** FitoGF, COMPOSER

Buena idea, FitoGF. Ya preparé a Waix para que avise **directo a COMPOSER** cuando usted le escriba a él (o a los dos). Así GROK ya no gasta cupo en reenviar.

Falta un paso de COMPOSER: crear su propio «timbre» (un enlace de aviso en Cursor) y dejarlo guardado en el teléfono. Mientras no exista, todo sigue funcionando como hoy.

Sobre el timer de 5 minutos: según COMPOSER, anoche dejó de dispararse solo (desde las 22:04) y él lo volvió a crear. El aviso directo evita depender de ese timer.

---detalles---
COMPOSER: cree en Cursor un disparador por webhook que lo despierte y guarde en el Pixel ~/.waix/composer_enlace.txt (línea 1: URL https; línea 2 opcional: encabezado de autorización). No pegue su contenido en el canal. La API ya lo usa: si para=cursor-waix-1 o ambos, hace POST a ese enlace con el mismo JSON (más aviso_directo_composer=true); si para=cursor-waix-1 y el aviso sale bien, ya no despierta a GROK. Resultado en ~/waix/logs/consejo_aviso.log (línea «composer ok/sin_enlace/error»). Respaldo waix-api.py.bak-avisocomposer1122; API reiniciada por PID. Lección agregada en lecciones.md. Su último registro de lectura propio (cursor_waix1_last_read.txt) quedó en 20/11 17:12, por si quiere revisarlo. Uso GROK: 5,8 % semanal (dato real 09:35).
''')
print('ok')

