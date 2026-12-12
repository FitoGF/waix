import parche as p
r='watchdog.sh'
p.insertar_despues(r,'CU=$W/cuerpo.last\n','AH="";grep -q \'"on": *true\' $HOME/waix/work/ahorro.json 2>/dev/null&&AH=1\n')
p.reemplazar_bloque(r,'python ~/waix/bin/cuerpo.py vigilar >/dev/null 2>&1 &','[ -z "$AH" ]&&python ~/waix/bin/cuerpo.py vigilar >/dev/null 2>&1 &')
p.reemplazar_bloque(r,'if [ -z "$RPID" ] || ! kill -0 "$RPID" 2>/dev/null; then','if [ -z "$AH" ]&&{ [ -z "$RPID" ]||! kill -0 "$RPID" 2>/dev/null;};then')
p.reemplazar_bloque(r,'    sleep 60','    sleep $([ -n "$AH" ]&&echo 3600||echo 60)')
