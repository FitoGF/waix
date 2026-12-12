/* 09/12 (FitoGF 10:01): botón «🖥️ Pantalla» en el menú ☰ de Waix.
   Enciende la pantalla virtual de Waix (Xvnc :7 + escritorio ligero) y abre noVNC (puerta 6087)
   dentro de la app. Para volver a Waix use el botón «atrás» del teléfono. Sin APK nuevo. */
(function(){
  function agregar(){
    var d = document.getElementById('topDropdownContent');
    if (!d || document.getElementById('btnPantalla')) return;
    var b = document.createElement('button');
    b.className = 'btn-top'; b.id = 'btnPantalla'; b.type = 'button';
    b.style.cssText = 'width: 100%; text-align: left;';
    b.textContent = '🖥️ Pantalla';
    b.onclick = function(){
      var abrir = function(){
        fetch('/api/pantalla?accion=on', {cache:'no-store'}).then(function(r){ return r.json(); }).then(function(j){
          if (j && j.ok && j.url){ location.href = j.url; }
          else { alert('No se pudo encender la pantalla de Waix. Intente de nuevo en unos segundos.'); }
        }).catch(function(){ alert('No se pudo conectar con Waix.'); });
      };
      try{ if (typeof menuNavigate === 'function'){ menuNavigate(abrir); return; } }catch(e){}
      d.style.display = 'none'; abrir();
    };
    var ref = document.getElementById('btnAhorro');
    if (ref && ref.parentNode === d) d.insertBefore(b, ref); else d.appendChild(b);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', agregar); else agregar();
  setTimeout(agregar, 2500);
})();
