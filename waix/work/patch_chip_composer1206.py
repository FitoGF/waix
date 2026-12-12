#!/usr/bin/env python3
from pathlib import Path
import shutil

src = Path("/data/data/com.termux/files/home/waix/www/index.html")
bak = Path("/data/data/com.termux/files/home/waix/www/index.html.bak-grok-composer1206")
if not bak.exists():
    shutil.copy2(src, bak)
    print("bak creado", bak, bak.stat().st_size)
else:
    print("bak ya existía", bak, bak.stat().st_size)

text = src.read_text(encoding="utf-8")
orig = text
n = 0

css_old = """.mentor-chip .mc-timer{font-weight:600;font-variant-numeric:tabular-nums;color:#93c5fd;opacity:.95;}"""
css_new = """.mentor-chip .mc-timer{font-weight:600;font-variant-numeric:tabular-nums;color:#93c5fd;opacity:.95;}
.mentor-chip .mc-ultima{font-weight:600;font-variant-numeric:tabular-nums;color:#c4b5fd;opacity:.95;}
.mentor-chip .mc-ultima.mc-stale{color:#fbbf24;}"""
if css_old not in text:
    raise SystemExit("css_old no encontrado")
if css_new not in text:
    text = text.replace(css_old, css_new, 1)
    n += 1
    print("ok css")
else:
    print("css ya aplicado")

html_old = """      <div class="mc-timer-row" title="Próxima revisión del chat"><span class="mc-timer-lbl">próx. revisión</span><span class="mc-timer" id="timer-cursor-waix-1">--:--</span></div>"""
html_new = """      <div class="mc-timer-row" title="Última y próxima revisión de COMPOSER"><span class="mc-timer-lbl">última <span class="mc-ultima" id="ultima-cursor-waix-1">—</span></span><span class="mc-timer-lbl">próx. <span class="mc-timer" id="timer-cursor-waix-1">--:--</span></span></div>"""
if html_old not in text:
    if html_new in text:
        print("html ya aplicado")
    else:
        raise SystemExit("html_old no encontrado")
else:
    text = text.replace(html_old, html_new, 1)
    n += 1
    print("ok html")

js_old = """    if(id==='cursor-waix-1'){ acTxt=''; acTit=''; } // 28/11 FitoGF: COMPOSER revisa solo cada 5 min, sin acuse
    var label=_etiquetaEstadoMentor(est);
    if(sin){
      sub.textContent='sin cupo';
      label='sin cupo';
    } else if(stale && est!=='trabajando'){
      sub.textContent='en espera';
    } else if(est==='trabajando'){"""

js_new = """    if(id==='cursor-waix-1'){ acTxt=''; acTit=''; } // 28/11 FitoGF: COMPOSER revisa solo cada 5 min, sin acuse
    // 06/12 GROK: la hora de la última revisión de COMPOSER siempre visible en el chip
    var _revComp='';
    if(id==='cursor-waix-1'){
      var ult=el.querySelector('#ultima-cursor-waix-1');
      var hh=_fmtHoraCorta(st.actualizado||'');
      _revComp=hh?('revisó '+hh):'';
      if(ult){
        ult.textContent=hh||'—';
        ult.title=st.actualizado?('Última revisión: '+st.actualizado):'Aún no hay hora de revisión';
        if(stale && hh) ult.classList.add('mc-stale'); else ult.classList.remove('mc-stale');
      }
    }
    var label=_etiquetaEstadoMentor(est);
    if(sin){
      sub.textContent='sin cupo';
      label='sin cupo';
    } else if(stale && est!=='trabajando'){
      sub.textContent=_revComp||'en espera';
    } else if(est==='trabajando'){"""

if js_old not in text:
    if "06/12 GROK: la hora de la última revisión de COMPOSER siempre visible" in text:
        print("js ya aplicado")
    else:
        raise SystemExit("js_old no encontrado")
else:
    text = text.replace(js_old, js_new, 1)
    n += 1
    print("ok js stale/sub")

js2_old = """    } else {
      sub.textContent=label;
    }"""
# This pattern may appear more than once; only the one after esperando_ok in renderEstadoMentores
js2_ctx_old = """    } else if(est==='esperando_ok'){
      sub.textContent='en cola';
    } else {
      sub.textContent=label;
    }"""
js2_ctx_new = """    } else if(est==='esperando_ok'){
      sub.textContent='en cola';
    } else {
      sub.textContent=_revComp||label;
    }"""
if js2_ctx_old not in text:
    if js2_ctx_new in text:
        print("js espera ya aplicado")
    else:
        raise SystemExit("js2_ctx_old no encontrado")
else:
    text = text.replace(js2_ctx_old, js2_ctx_new, 1)
    n += 1
    print("ok js espera")

if text == orig and n == 0:
    print("sin cambios nuevos")
else:
    src.write_text(text, encoding="utf-8")
    print("escrito", src, "cambios", n, "bytes", len(text.encode("utf-8")))
