
import json,os,time,datetime,subprocess,tempfile,shutil,textwrap
H=os.path.expanduser
now=datetime.datetime.now().astimezone().isoformat(timespec='seconds')
PDIR=H('~/.waix/entrenamiento/proyectos')
def paso(i,titulo,tarea,archivo,prueba,pistas,ctx):
    return dict(id=i,titulo=titulo,tarea=tarea,archivo=archivo,fmt='python',estado='pendiente',check=dict(tipo='py_func',prueba=prueba,esperado='OK'),pistas=pistas,contexto=ctx)
P={}
P['avatar_2']=dict(nombre='Avatar 2: el avatar usa anatomía y física',prioridad=2.0,dir='~/waix/work/proyecto_avatar_2',chat_claves=['avatar 2','avatar2'],
 leccion='Cada paso del avatar consulta la biblioteca (anatomía o física) antes de escribir código; un cambio por vez, probado.',
 pedido='FitoGF 24/11 07:58-08:09: proyecto Avatar 2 (8 tareas: mirarlo, saludo real, caras, pensando/dormido, boca real, aspecto, no perderse, ahorrar batería) aplicando la biblioteca de anatomía y física.',
 pasos=[
 paso(1,'No perderse','Escribe limites.py con pegar_borde(x,y,w,h,W,H)->(x,y): y queda entre 0 y H-h; x va a 0 si el centro (x+w/2) es menor que W/2, si no a W-w. Devuelve enteros.','limites.py',
  "from limites import pegar_borde as p\nok=p(-50,100,140,180,411,816)==(0,100) and p(300,900,140,180,411,816)==(271,636) and p(150,100,140,180,411,816)==(271,100) and p(10,-5,140,180,411,816)==(0,0)\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca física: «no salir de la pantalla»','max(0, min(y, H-h))'],'Física: límites y borde más cercano.'),
 paso(2,'Mirarlo a usted','Escribe mirar.py con direccion_ojos(cx,cy,tx,ty,max_d=4)->(dx,dy): vector desde el ojo (cx,cy) hacia el toque (tx,ty), de largo como máximo max_d; (0.0,0.0) si es el mismo punto; redondea a 2 decimales y devuelve floats.','mirar.py',
  "from mirar import direccion_ojos as d\nok=d(0,0,10,0)==(4.0,0.0) and d(0,0,0,0)==(0.0,0.0) and d(0,0,3,4,max_d=10)==(3.0,4.0) and d(0,0,0,-8)==(0.0,-4.0)\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca física: «vectores y distancia»','Biblioteca anatomía: «ojos y mirada»'],'Pitágoras y límite de largo.'),
 paso(3,'Saludo de verdad','Escribe saludo.py con angulos_saludo(t)->dict con claves hombro, codo, muneca (grados) para t de 0 a 1. Respeta la anatomía: hombro 0..180, codo 0..150 (nunca negativo), muneca -70..80. El codo y la muñeca deben cambiar con t (la mano va y viene).','saludo.py',
  "from saludo import angulos_saludo as a\nts=[i/8 for i in range(9)]\nr=[a(t) for t in ts]\nok=all(0<=x['hombro']<=180 and 0<=x['codo']<=150 and -70<=x['muneca']<=80 for x in r)\nok=ok and len({round(x['muneca'],1) for x in r})>=3\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca anatomía: «brazo y codo»','import math; math.sin'],'Anatomía del brazo.'),
 paso(4,'Caras','Escribe caras.py con cara_para(texto)->str: devuelve feliz, triste, sorprendido, pensando o neutral según palabras del texto (gracias/genial -> feliz; lo siento/error -> triste; wow/increíble -> sorprendido; pensando/un momento -> pensando; si no, neutral). Sin importar mayúsculas.','caras.py',
  "from caras import cara_para as c\nok=c('¡Genial, gracias!')=='feliz' and c('Lo siento, hubo un error')=='triste' and c('Wow')=='sorprendido' and c('Un momento, estoy pensando')=='pensando' and c('Hola')=='neutral'\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca anatomía: «músculos de la cara»','texto.lower()'],'Expresiones de la cara.'),
 ])
P['detector_vr']=dict(nombre='Detector VR: reconocer, explicar y traducir',prioridad=3.0,dir='~/waix/work/proyecto_detector_vr',chat_claves=['detector vr','detector'],
 leccion='Primero reconocer y recordar objetos; luego explicar el objeto tocado o nombrado; luego traducir texto de la cámara. Sin internet cuando se pueda.',
 pedido='FitoGF 24/11 07:14-07:19: entrenamiento Detector VR: reconocer y recordar objetos (paño, aguacate, espejuelos), explicar un objeto al tocarlo o nombrarlo, traducir en vivo.',
 pasos=[
 paso(1,'Recordar objetos','Escribe memoria_objetos.py con guardar(nombre, rasgos, archivo) que agrega {nombre: rasgos} a un JSON, y reconocer(rasgos, archivo, umbral=0.9)->nombre o None usando similitud coseno (el más parecido si pasa el umbral).','memoria_objetos.py',
  "import os,tempfile\nfrom memoria_objetos import guardar,reconocer\nf=os.path.join(tempfile.mkdtemp(),'m.json')\nguardar('aguacate',[1,0,0],f); guardar('pano',[0,1,0],f)\nok=reconocer([0.9,0.1,0],f)=='aguacate' and reconocer([0,1,0.05],f)=='pano' and reconocer([0,0,1],f) is None\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca física: «similitud coseno»','json.load / json.dump'],'Coseno entre listas.'),
 paso(2,'Objeto tocado','Escribe tocar.py con objeto_en_toque(objetos, tx, ty)->nombre o None; objetos es una lista de dict con nombre,x,y,w,h. Si el toque cae en varias cajas, devuelve la de menor área.','tocar.py',
  "from tocar import objeto_en_toque as o\nobs=[dict(nombre='mesa',x=0,y=0,w=300,h=300),dict(nombre='aguacate',x=40,y=40,w=20,h=20)]\nok=o(obs,50,50)=='aguacate' and o(obs,200,200)=='mesa' and o(obs,400,10) is None\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca tecnología: «tocar un objeto en la imagen»'],'Punto dentro de rectángulo.'),
 paso(3,'Explicar el objeto','Escribe explicar.py con explicar_objeto(nombre, fichas)->str. fichas es un dict nombre -> {que, uso}. Devuelve «<Nombre>: <que>. Sirve para <uso>.» (nombre con mayúscula inicial) o «No conozco ese objeto todavía.» si no está.','explicar.py',
  "from explicar import explicar_objeto as e\nf={'aguacate':{'que':'una fruta verde','uso':'comer'}}\nok=e('aguacate',f)=='Aguacate: una fruta verde. Sirve para comer.' and e('mesa',f)=='No conozco ese objeto todavía.'\nprint('OK' if ok else 'FALLA')\n",
  ['f-string','nombre.capitalize()'],'Respuesta corta, también para voz.'),
 paso(4,'Traducir texto','Escribe traducir.py con traducir_texto(texto, glosario)->str: traduce palabra por palabra (busca en minúsculas), deja igual las que no están y respeta la mayúscula inicial de cada palabra.','traducir.py',
  "from traducir import traducir_texto as t\ng={'hello':'hola','exit':'salida'}\nok=t('Hello world',g)=='Hola world' and t('exit',g)=='salida' and t('',g)==''\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca tecnología: «traducir con glosario»','texto.split()'],'Traducir sin internet.'),
 ])
P['auto_obd']=dict(nombre='Titiritero: app propia del auto (OBD)',prioridad=2.5,dir='~/waix/work/proyecto_auto_obd',chat_claves=['obd','app del auto','ymobd'],
 leccion='Primera práctica de Titiritero: hablar con el adaptador del auto. Solo lectura, nunca órdenes al motor. Se prueba con un simulador, sin auto.',
 pedido='FitoGF 24/11 08:37-08:54: clonar y modificar apps; primera app YMOBD; la app propia de diagnóstico del auto es la primera práctica de Titiritero (español, sin envío de datos).',
 nota_mentor='24/11 12 h grok-bot: YMOBD 306 analizada en el box: es una app uni-app (lógica en JS dentro de assets/apps/__UNI__1ECA91C/www). Ya trae español en su selector de idioma. Envíos de datos hallados: estadística de DCloud (tongji), registro a Aliyun (ymobd-log ... /track), Firebase y nube uniCloud (bspapp). Instalar una copia re-firmada encima de la original no se puede sin desinstalarla (necesita OK de FitoGF).',
 pasos=[
 paso(1,'Leer datos en vivo','Escribe obd.py con pid_rpm(resp), pid_velocidad(resp), pid_temp(resp) que leen respuestas tipo «41 0C 1A F8». rpm=(A*256+B)/4, velocidad=A, temp=A-40. Devuelven números.','obd.py',
  "from obd import pid_rpm,pid_velocidad,pid_temp\nok=pid_rpm('41 0C 1A F8')==1726 and pid_velocidad('41 0D 3C')==60 and pid_temp('41 05 7B')==83\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca tecnología: «fórmulas OBD comunes»','int(x, 16)'],'Bytes en hexadecimal.'),
 paso(2,'Códigos de falla','Escribe dtc.py con decodificar_dtc(dos_bytes)->str: recibe «01 33» y devuelve «P0133». Letra por los 2 bits altos (P,C,B,U), dígito por los 2 siguientes, y los 3 caracteres hex restantes en mayúscula.','dtc.py',
  "from dtc import decodificar_dtc as d\nok=d('01 33')=='P0133' and d('41 23')=='C0123' and d('C1 23')=='U0123' and d('9A BC')=='B1ABC'\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca tecnología: «códigos de falla (DTC)»','b >> 6'],'Bits del primer byte.'),
 paso(3,'Solo lectura','Escribe seguro.py con comando_seguro(cmd)->bool: True solo para modos 01, 03 y 09 (ej. 010C, 03, 0902) y para ATZ, ATE0, ATSP0, ATRV; False para todo lo demás (04 borra fallas). Ignora espacios y mayúsculas.','seguro.py',
  "from seguro import comando_seguro as s\nok=s('010C') and s('03') and s('09 02') and s('atz') and not s('04') and not s('2E F1 90') and not s('')\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca tecnología: «seguridad OBD: solo lectura»'],'Nunca órdenes al motor.'),
 paso(4,'Simulador del adaptador','Escribe simulador.py con responder(cmd)->str que imita un adaptador ELM327 sin auto: 010C -> «41 0C 1A F8», 010D -> «41 0D 3C», 0105 -> «41 05 7B», ATZ -> «ELM327 v1.5», y «NO DATA» para lo demás.','simulador.py',
  "from simulador import responder as r\nok=r('010C')=='41 0C 1A F8' and r('010D')=='41 0D 3C' and r('ATZ')=='ELM327 v1.5' and r('0199')=='NO DATA'\nprint('OK' if ok else 'FALLA')\n",
  ['dict con respuestas'],'Probar sin auto.'),
 ])
P['voz_garganta_2']=dict(nombre='Garganta 2: voz con anatomía',prioridad=3.5,dir='~/waix/work/proyecto_voz_garganta',chat_claves=['garganta 2','garganta'],
 leccion='La voz y la boca del avatar siguen la anatomía real: dónde se forma cada letra, si vibran las cuerdas y cómo se abre la boca.',
 pedido='FitoGF 24/11 08:14: aplicar el proyecto garganta y mejorarlo con anatomía y medicina.',
 pasos=[
 paso(1,'Dónde se forma cada letra','Escribe articulacion.py con punto_articulacion(letra)->str: labios (m,p,b), dientes (f,t,d), alveolos (s,n,l,r), paladar (ñ,y), velo (k,g,j), vocal (a,e,i,o,u), muda (h). Sin importar mayúsculas.','articulacion.py',
  "from articulacion import punto_articulacion as p\nok=p('m')=='labios' and p('B')=='labios' and p('f')=='dientes' and p('t')=='dientes' and p('s')=='alveolos' and p('ñ')=='paladar' and p('k')=='velo' and p('a')=='vocal' and p('h')=='muda'\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca anatomía: «punto de articulación»'],'Anatomía de la boca.'),
 paso(2,'Sonora o sorda','Escribe sonora.py con es_sonora(letra)->bool: True si vibran las cuerdas (vocales y b,d,g,m,n,l,r,y), False si no (p,t,k,f,s,j,h).','sonora.py',
  "from sonora import es_sonora as s\nok=s('a') and s('m') and s('b') and not s('p') and not s('s') and not s('f')\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca anatomía: «sonidos sonoros y sordos»'],'Cuerdas vocales.'),
 paso(3,'Boca del avatar','Escribe boca.py con boca_para(letra)->dict con apertura (0 a 1), labios_cerrados (bool) y redondeado (bool): m,p,b cerrados con apertura 0; a más abierta que e, y e más que i; o y u redondeados.','boca.py',
  "from boca import boca_para as b\nm,a,e,i,u=[b(x) for x in 'maeiu']\nok=m['labios_cerrados'] and m['apertura']==0 and a['apertura']>e['apertura']>i['apertura'] and u['redondeado'] and not a['labios_cerrados']\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca anatomía: «boca al hablar»'],'Boca que sigue la voz.'),
 ])
P['android_auto']=dict(nombre='Android Auto: Waix útil al manejar',prioridad=4.0,dir='~/waix/work/proyecto_android_auto',chat_claves=['android auto'],
 leccion='Al manejar: respuestas cortas, por voz y nada que distraiga. Primero entender Android Auto; mostrar Waix en la pantalla del auto es un paso grande que necesita OK de FitoGF.',
 pedido='FitoGF 24/11 07:14: proyecto Android Auto, empezando por lo básico, respuestas cortas y por voz.',
 pasos=[
 paso(1,'Respuesta corta','Escribe modo_auto.py con respuesta_corta(texto, max_palabras=15)->str: se queda con la primera oración (hasta el primer punto, ! o ?) y la corta a max_palabras palabras.','modo_auto.py',
  "from modo_auto import respuesta_corta as r\nok=r('Gire a la derecha. Luego siga recto.')=='Gire a la derecha.' and len(r(' '.join(['uno']*30)).split())==15 and r('')==''\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca tecnología: «Android Auto»','re.split'],'Escuchar, no leer.'),
 paso(2,'Seguro al manejar','Escribe seguro_auto.py con es_seguro_en_auto(accion)->bool: True para musica, llamar, navegar, responder_voz; False para video, leer_largo, escribir, foto y cualquier otra.','seguro_auto.py',
  "from seguro_auto import es_seguro_en_auto as s\nok=s('musica') and s('navegar') and s('responder_voz') and not s('video') and not s('escribir') and not s('jugar')\nprint('OK' if ok else 'FALLA')\n",
  ['Biblioteca tecnología: «Android Auto»'],'Nada que distraiga.'),
 ])
creados=[]
for slug,d in P.items():
    f=os.path.join(PDIR,slug+'.json')
    if os.path.exists(f): print('ya existe',slug); continue
    base=dict(slug=slug,urgente=False,creado=now,estado='activo',copiar=[],destino=[],saltar=False)
    base.update(d); base.setdefault('nota_mentor','')
    base['nota_mentor']=(base['nota_mentor']+' ' if base['nota_mentor'] else '')+now+' creado por grok-bot (mentoría 12 h, pedidos de FitoGF).'
    os.makedirs(H(base['dir']),exist_ok=True)
    json.dump(base,open(f,'w'),ensure_ascii=False,indent=1); creados.append(slug)
print('creados',creados)
