
// 24/11 (pedido de FitoGF): Biblioteca
var _bibPila = [], _bibSig = null, _bibRutaAct = '';
var _BIB_NOMBRE = {indispensable: '⭐ Indispensable', indispensable_por_lenguaje: '💻 Indispensable por lenguaje', complementario: '📎 Complementario'};
function _bibEl(tag, txt, css) { var e = document.createElement(tag); if (txt != null) e.textContent = txt; if (css) e.style.cssText = css; return e; }
function bibAbrir() { var p = document.getElementById('bibPanel'); p.style.display = 'flex'; bibMostrarLista(); bibCargar(); }
function bibCerrar() { document.getElementById('bibPanel').style.display = 'none'; }
function bibMostrarLista() { _bibPila = []; document.getElementById('bibLista').style.display = ''; document.getElementById('bibLector').style.display = 'none'; document.getElementById('bibVolver').style.display = 'none'; document.getElementById('bibTitulo').textContent = '📚 Biblioteca'; }
function bibVolver() { _bibPila.pop(); var r = _bibPila.pop(); if (r) bibLeer(r); else bibMostrarLista(); }
async function bibCargar() {
  var g = document.getElementById('bibGrupos');
  try {
    var d = await api('/api/biblioteca');
    if (!d.ok) { g.textContent = d.error || 'No se pudo leer el catálogo.'; return; }
    g.innerHTML = '';
    var cab = _bibEl('div', null, 'opacity:.8; margin-bottom:8px;');
    cab.appendChild(_bibEl('div', d.descripcion || ''));
    cab.appendChild(_bibEl('div', 'Estado: ' + (d.estado || '—') + ' · ' + d.total + ' estantes · actualizado ' + (d.actualizado || '—'), 'font-size:.75rem; margin-top:4px;'));
    g.appendChild(cab);
    Object.keys(d.grupos).forEach(function (n) {
      var es = d.grupos[n] || []; if (!es.length && !_BIB_NOMBRE[n]) return;
      var sec = _bibEl('div', null, 'margin:12px 0 6px;');
      sec.appendChild(_bibEl('b', (_BIB_NOMBRE[n] || n) + ' (' + es.length + ')'));
      if (d.niveles && d.niveles[n]) sec.appendChild(_bibEl('div', d.niveles[n], 'opacity:.65; font-size:.75rem;'));
      g.appendChild(sec);
      es.forEach(function (e) {
        var c = _bibEl('div', null, 'background:var(--card); border:1px solid var(--border); border-radius:12px; padding:8px 10px; margin-bottom:6px;' + (e.activo ? '' : 'opacity:.55;'));
        var t = _bibEl('div', null, 'cursor:pointer;'); t.onclick = function () { bibLeer(e.ruta); };
        t.appendChild(_bibEl('div', (e.carpeta ? '📁 ' : '📄 ') + (e.tema || e.ruta), 'font-weight:600;'));
        t.appendChild(_bibEl('div', (e.tipo || '') + ' · ' + (e.entradas == null ? '?' : e.entradas) + ' entradas · ' + (e.activo ? '🟢 activo' : '⚪ inactivo') + (e.existe ? '' : ' · ⚠️ no existe'), 'font-size:.75rem; opacity:.8;'));
        t.appendChild(_bibEl('div', e.ruta, 'font-size:.7rem; opacity:.55; word-break:break-all;'));
        c.appendChild(t);
        var bar = _bibEl('div', null, 'display:flex; flex-wrap:wrap; gap:6px; margin-top:6px; align-items:center;');
        var b1 = _bibEl('button', '📖 Leer'); b1.className = 'chip'; b1.onclick = function () { bibLeer(e.ruta); }; bar.appendChild(b1);
        var sel = document.createElement('select'); sel.style.cssText = 'border-radius:12px; padding:4px; background:var(--bg); color:var(--text); border:1px solid var(--border); font-size:.75rem;';
        ['indispensable', 'indispensable_por_lenguaje', 'complementario'].forEach(function (v) { var o = _bibEl('option', v.replace(/_/g, ' ')); o.value = v; if (v === e.nivel) o.selected = true; sel.appendChild(o); });
        sel.onchange = function () { var v = sel.value; sel.value = e.nivel; bibAccion({accion: 'nivel', ruta: e.ruta, nivel: v}, '¿Cambiar «' + (e.tema || e.ruta) + '» a nivel ' + v.replace(/_/g, ' ') + '?'); };
        bar.appendChild(sel);
        if (e.activo) { var b2 = _bibEl('button', '🚫 Quitar'); b2.className = 'chip'; b2.onclick = function () { bibAccion({accion: 'quitar', ruta: e.ruta}, '¿Quitar «' + (e.tema || e.ruta) + '» de la biblioteca? El archivo NO se borra: solo queda inactivo.'); }; bar.appendChild(b2); }
        c.appendChild(bar); g.appendChild(c);
      });
    });
  } catch (err) { g.textContent = 'No se pudo cargar la biblioteca.'; }
}
async function bibAccion(body, pregunta) {
  if (pregunta && !confirm(pregunta)) return;
  if (body.accion !== 'actualizar') body.confirmar = true;
  var m = document.getElementById('bibMsg'); m.textContent = 'Un momento…';
  try {
    var d = await api('/api/biblioteca/accion', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
    m.textContent = d.ok ? ('✅ ' + (d.msg || 'Hecho.')) : ('⚠️ ' + (d.error || 'No se pudo.'));
  } catch (err) { m.textContent = '⚠️ No se pudo hacer ahora.'; }
  bibCargar();
}
function bibAgregarForm() { var f = document.getElementById('bibAgregar'); f.style.display = f.style.display === 'none' ? '' : 'none'; }
function bibAgregarOk() {
  var r = document.getElementById('bibARuta').value.trim(), t = document.getElementById('bibATema').value.trim(), n = document.getElementById('bibANivel').value;
  if (!r || !t) { document.getElementById('bibMsg').textContent = '⚠️ Falta la ruta o el tema.'; return; }
  bibAccion({accion: 'agregar', ruta: r, tema: t, nivel: n}, '¿Agregar «' + t + '» (' + r + ') como ' + n.replace(/_/g, ' ') + '?').then(function () { document.getElementById('bibAgregar').style.display = 'none'; });
}
async function bibDonde() {
  var q = document.getElementById('bibQ').value.trim(), o = document.getElementById('bibDondeRes'); if (!q) { o.innerHTML = ''; return; }
  o.textContent = 'Buscando…';
  try {
    var d = await api('/api/biblioteca/donde?q=' + encodeURIComponent(q)); o.innerHTML = '';
    if (!d.ok) { o.textContent = d.error || 'No se pudo buscar.'; return; }
    if (!d.resultados.length) { o.textContent = 'No encontré «' + q + '» en la biblioteca.'; return; }
    var box = _bibEl('div', null, 'background:var(--card); border:1px solid var(--border); border-radius:12px; padding:8px 10px; margin-bottom:8px;');
    box.appendChild(_bibEl('div', 'Encontré «' + q + '» en ' + d.resultados.length + ' archivo(s):', 'opacity:.8; margin-bottom:4px;'));
    d.resultados.forEach(function (r) {
      var it = _bibEl('div', null, 'margin:6px 0; cursor:pointer;'); it.onclick = function () { bibLeer(r.archivo); };
      it.appendChild(_bibEl('div', '📄 ' + r.archivo + ' (' + r.veces + ' veces)', 'font-weight:600; word-break:break-all;'));
      (r.ejemplos || []).forEach(function (x) { it.appendChild(_bibEl('div', x.linea + ': ' + x.texto, 'font-size:.72rem; opacity:.7; word-break:break-word;')); });
      box.appendChild(it);
    });
    var cl = _bibEl('button', 'Cerrar búsqueda'); cl.className = 'chip'; cl.onclick = function () { o.innerHTML = ''; }; box.appendChild(cl);
    o.appendChild(box);
  } catch (err) { o.textContent = 'No se pudo buscar ahora.'; }
}
async function bibLeer(ruta) {
  document.getElementById('bibLista').style.display = 'none'; document.getElementById('bibLector').style.display = '';
  document.getElementById('bibVolver').style.display = ''; document.getElementById('bibTitulo').textContent = '📖 ' + ruta.split('/').pop();
  _bibPila.push(ruta); _bibRutaAct = ruta; _bibSig = null;
  var info = document.getElementById('bibLectorInfo'), ar = document.getElementById('bibLectorArch'), tx = document.getElementById('bibLectorTxt'), mas = document.getElementById('bibMas');
  info.textContent = 'Cargando…'; ar.innerHTML = ''; tx.textContent = ''; tx.style.display = 'none'; mas.style.display = 'none';
  document.getElementById('bibLector').scrollTop = 0;
  try {
    var d = await api('/api/biblioteca/leer?ruta=' + encodeURIComponent(ruta));
    if (!d.ok) { info.textContent = '⚠️ ' + (d.error || 'No se pudo leer.'); return; }
    info.textContent = d.ruta;
    if (d.carpeta) {
      info.textContent = '📁 ' + d.ruta + ' · ' + d.archivos.length + ' archivo(s). Toque uno para leerlo.';
      d.archivos.forEach(function (f) {
        var it = _bibEl('div', (f.carpeta ? '📁 ' : '📄 ') + f.nombre + (f.bytes != null ? '  (' + Math.max(1, Math.round(f.bytes / 1024)) + ' KB)' : ''), 'background:var(--card); border:1px solid var(--border); border-radius:12px; padding:8px 10px; margin-bottom:6px; cursor:pointer; word-break:break-all;');
        it.onclick = function () { bibLeer(f.ruta); }; ar.appendChild(it);
      });
      return;
    }
    tx.style.display = ''; tx.textContent = d.texto; _bibSig = d.siguiente;
    info.textContent = d.ruta + ' · ' + Math.max(1, Math.round(d.bytes / 1024)) + ' KB';
    mas.style.display = _bibSig != null ? '' : 'none';
  } catch (err) { info.textContent = '⚠️ No se pudo leer ahora.'; }
}
async function bibMas() {
  if (_bibSig == null) return; var mas = document.getElementById('bibMas'); mas.disabled = true;
  try {
    var d = await api('/api/biblioteca/leer?ruta=' + encodeURIComponent(_bibRutaAct) + '&desde=' + _bibSig);
    if (d.ok && !d.carpeta) { document.getElementById('bibLectorTxt').textContent += d.texto; _bibSig = d.siguiente; }
  } catch (err) {}
  mas.disabled = false; mas.style.display = _bibSig != null ? '' : 'none';
}
