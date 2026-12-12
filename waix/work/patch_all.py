# -*- coding: utf-8 -*-
import os, shutil, sys, json, re
H = os.path.expanduser
def bak(p, suf):
    b = p + ".bak-" + suf
    if not os.path.exists(b): shutil.copy2(p, b); print("bak", b)
def rep(src, old, new, n=1, nombre=""):
    if src.count(old) < 1:
        print("ERROR no encontrado:", nombre or old[:60]); sys.exit(1)
    return src.replace(old, new, n)

# ---------- 1) waix-api.py ----------
p = H("~/waix/bin/waix-api.py"); bak(p, "avisoreint1125"); s = open(p, encoding="utf-8").read()

helper = '''def _post_con_reintentos(url, datos, headers, esperas=(0, 5, 15, 45, 120, 300)):
    # 25/11 (GROK): el aviso al mentor se perdia si el telefono perdia red justo al enviar (URLError 10:09). Reintenta con espera creciente;
    # no reintenta errores 4xx (clave mala, ruta mala). Corre en el hilo del aviso, nunca bloquea el panel.
    import time as _t, urllib.error as _ue
    r = "?"
    for i, w in enumerate(esperas):
        if w: _t.sleep(w)
        try:
            urllib.request.urlopen(urllib.request.Request(url, data=datos, headers=headers, method="POST"), timeout=20).read()
            return "ok" if i == 0 else "ok (intento %d)" % (i + 1)
        except _ue.HTTPError as e:
            r = "HTTPError %s" % e.code
            if e.code < 500 and e.code != 429: return r
        except Exception as e:
            r = type(e).__name__ + " " + str(getattr(e, "code", ""))
        try:
            with open(os.path.expanduser("~/waix/logs/consejo_aviso.log"), "a") as f: f.write("%s intento %d/%d fallo: %s\\n" % (time.strftime("%Y-%m-%dT%H:%M:%S") + "-03:00", i + 1, len(esperas), r))
        except Exception: pass
    return "%s tras %d intentos" % (r, len(esperas))


'''
s = rep(s, 'def _avisar_consejo(texto, hora,', helper + 'def _avisar_consejo(texto, hora,', nombre="def _avisar_consejo")
old = '''        try:
            urllib.request.urlopen(urllib.request.Request(lin[0], data=datos, headers=h, method="POST"), timeout=20).read()
            r = "ok"
        except Exception as e:
            r = type(e).__name__ + " " + str(getattr(e, "code", ""))
        try:
            with open(os.path.expanduser("~/waix/logs/consejo_aviso.log"), "a") as f: f.write("%s %s\\n" % (hora, r))
        except Exception: pass
        try:
            if para in ("ambos", "grok-bot", ""): _acuse_mentor("grok-bot", "entregado" if r == "ok" else "fallo", hora)
        except Exception: pass'''
new = '''        r = _post_con_reintentos(lin[0], datos, h)  # 25/11 GROK: 6 intentos (0,5,15,45,120,300 s) antes de dar «no llegó»
        try:
            with open(os.path.expanduser("~/waix/logs/consejo_aviso.log"), "a") as f: f.write("%s %s\\n" % (hora, r))
        except Exception: pass
        try:
            if para in ("ambos", "grok-bot", ""): _acuse_mentor("grok-bot", "entregado" if r.startswith("ok") else "fallo", hora)
        except Exception: pass'''
s = rep(s, old, new, nombre="bloque grok webhook")

# MIME apk en /proyecto/ y /creaciones/
s = rep(s, '".mp3": "audio/mpeg", ".wav": "audio/wav"}.get(os.path.splitext(fp)[1].lower(), "application/octet-stream")',
           '".mp3": "audio/mpeg", ".wav": "audio/wav", ".apk": "application/vnd.android.package-archive"}.get(os.path.splitext(fp)[1].lower(), "application/octet-stream")', nombre="mime proyecto")
s = rep(s, '".mid": "audio/midi", ".mp4": "video/mp4"}.get(os.path.splitext(fp)[1].lower(), "application/octet-stream")',
           '".mid": "audio/midi", ".mp4": "video/mp4", ".apk": "application/vnd.android.package-archive"}.get(os.path.splitext(fp)[1].lower(), "application/octet-stream")', nombre="mime creaciones")
open(p, "w", encoding="utf-8").write(s); print("api ok")

# ---------- 2) mis_proyectos.py (categorias como Actividades) ----------
p = H("~/waix/bin/mis_proyectos.py"); bak(p, "categorias1125"); s = open(p, encoding="utf-8").read()
s = rep(s, '''        if pr.get("estado") != "produccion" or slug.startswith(PRACTICA) or "emergencia" in slug: continue''',
'''        if pr.get("estado") != "produccion": continue
        cat = categoria(pr, slug)''', nombre="filtro")
s = rep(s, '''                    "pasos": len(pasos), "archivos": arch, "uso": uso})''',
'''                    "pasos": len(pasos), "archivos": arch, "uso": uso, "categoria": cat})''', nombre="res")
s = rep(s, '''def listar():''', '''def categoria(pr, slug):
    """Misma clasificacion que la ventana Actividades: Proyecto / Maestria / Entrenamiento."""
    if pr.get("tipo") == "maestria" or slug.startswith("maestria_"): return "maestria"
    if pr.get("tipo") == "entrenamiento" or slug.startswith(PRACTICA) or "emergencia" in slug or slug in ("ejercicio_local", "ciclo_reposo"): return "entrenamiento"
    return "proyecto"

def listar():''', nombre="def listar")
open(p, "w", encoding="utf-8").write(s); print("mis_proyectos ok")

# ---------- 3) index.html (UI Mis proyectos) ----------
p = H("~/waix/www/index.html"); bak(p, "misproycat1125"); s = open(p, encoding="utf-8").read()
s = rep(s, "  var datos=[], vista='lista';",
"  var datos=[], vista='lista', cat='proyecto', filtro='todas';\n  var CATS=[['proyecto','🛠️ Proyectos'],['maestria','🎓 Maestrías'],['entrenamiento','🏋️ Entrenamientos']];\n  var FILTROS=[['todas','Todas'],['usar','Se pueden usar'],['app','Dentro de la app'],['sin','Sin forma de uso']];\n  function tipoUso(p){ var u=p.uso; if(!u) return 'sin'; return u.tipo==='app'?'app':'usar'; }",
 nombre="vars")
s = rep(s, """    else if(u&&u.tipo==='apk') b='<a class="chip" href="'+esc(u.url)+'" download style="text-decoration:none">⬇️ '+esc(u.texto||'Bajar')+'</a>';""",
"""    else if(u&&u.tipo==='apk') b='<button class="chip" onclick="mpInstalar('+i+')">⬇️ '+esc(u.texto||'Bajar e instalar')+'</button>';""", nombre="apk btn")
old_pintar = s[s.index("  function pintar(){"):s.index("  window.openMisProyectos=")]
new_pintar = """  function pintar(){
    vista='lista'; document.getElementById('mpFrame').style.display='none'; var L=document.getElementById('mpLista'); L.style.display='block';
    document.getElementById('mpTitulo').textContent='📦 Mis proyectos';
    if(!datos.length){ L.innerHTML='<p style="opacity:.7">Todavía no hay proyectos terminados.</p>'; return; }
    var cuenta={}; datos.forEach(function(p){ cuenta[p.categoria||'proyecto']=(cuenta[p.categoria||'proyecto']||0)+1; });
    var delCat=datos.map(function(p,i){return {p:p,i:i};}).filter(function(x){ return (x.p.categoria||'proyecto')===cat; });
    var cf={}; delCat.forEach(function(x){ var t=tipoUso(x.p); cf[t]=(cf[t]||0)+1; });
    var chip=function(act,txt,fn){ return '<button type="button" class="chip" style="'+(act?'background:#3b82f6;color:#fff;':'')+'" onclick="'+fn+'">'+txt+'</button>'; };
    var h1=CATS.filter(function(c){return cuenta[c[0]]||c[0]===cat;}).map(function(c){ return chip(c[0]===cat, c[1]+' ('+(cuenta[c[0]]||0)+')', "mpCat('"+c[0]+"')"); }).join(' ');
    var h2=FILTROS.map(function(f){ return chip(f[0]===filtro, f[1]+(f[0]==='todas'?'':' ('+(cf[f[0]]||0)+')'), "mpFiltro('"+f[0]+"')"); }).join(' ');
    var lista=delCat.filter(function(x){ return filtro==='todas'||tipoUso(x.p)===filtro; });
    L.innerHTML='<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px">'+h1+'</div>'+
      '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px">'+h2+'</div>'+
      '<p style="font-size:.85rem;opacity:.8;margin:0 0 10px">'+lista.length+' terminados en esta categoría.</p>'+
      (lista.length?lista.map(function(x){return card(x.p,x.i);}).join(''):'<p style="opacity:.7">Nada aquí todavía.</p>');
  }
  window.mpCat=function(c){ cat=c; filtro='todas'; pintar(); };
  window.mpFiltro=function(f){ filtro=f; pintar(); };
  window.mpInstalar=function(i){
    var u=datos[i].uso.url, MIME='application/vnd.android.package-archive';
    try{
      if(window.WaixNative && WaixNative.instalarApk){ WaixNative.instalarApk(u); return; }
      if(window.WaixNative && WaixNative.open){ WaixNative.open(u, MIME); alert('Se abrirá el instalador. Si Android pide permiso, active «Instalar apps desconocidas» para Waix y toque de nuevo.'); return; }
    }catch(e){}
    location.href=u;
  };
"""
s = s.replace(old_pintar, new_pintar, 1)
open(p, "w", encoding="utf-8").write(s); print("index ok")

# ---------- 4) bioguilds jugable ----------
uf = H("~/waix/www/mis_proyectos_uso.json"); bak(uf, "bioguilds1125")
d = json.load(open(uf))
d["bioguilds"] = {"tipo": "web", "url": "/proyecto/bioguilds/jugar.html", "texto": "Abrir"}
json.dump(d, open(uf, "w"), ensure_ascii=False, indent=1); print("uso ok", list(d.keys())[:6])
