path = '/data/data/com.termux/files/home/waix/www/index.html'
with open(path, 'r') as f:
    content = f.read()

# Vamos a reemplazar el header y el backstage para agregar pestañas (Log / Código)
old_header = '''  <div class="top-actions">
    <button class="btn-top" id="btnBs" onclick="toggleBackstage()">🎭 Backstage</button>
  </div>'''

new_header = '''  <div class="top-actions">
    <button class="btn-top" id="btnBs" onclick="toggleBackstage()">🎭 Backstage</button>
  </div>'''

# Añadiremos selector de pestañas dentro de #backstage y el visor de código
old_bs = '''<!-- Backstage view -->
<div id="backstage">
  <div id="bs-log"></div>
</div>'''

new_bs = '''<!-- Backstage view -->
<div id="backstage">
  <div style="display:flex; background:var(--card); border-bottom:1px solid var(--border); padding:8px; gap:8px;">
    <button class="chip active" id="bsTabLog" onclick="switchBsTab('log')">📋 Eventos</button>
    <button class="chip" id="bsTabCode" onclick="switchBsTab('code')">💻 Código</button>
  </div>
  <div id="bs-log" style="flex:1; overflow-y:auto; padding:12px; display:flex; flex-direction:column; gap:6px;"></div>
  <div id="bs-code-view" style="flex:1; display:none; flex-direction:column; overflow:hidden;">
    <div style="padding:8px; background:var(--card); display:flex; gap:6px; align-items:center;">
      <select id="codeFileSelect" onchange="loadCodeFile()" style="background:var(--bg); color:var(--text); border:1px solid var(--border); padding:4px; border-radius:4px;">
        <option value="waix-api.py">waix-api.py</option>
        <option value="colmena.py">colmena.py</option>
        <option value="index.html">index.html</option>
      </select>
      <button class="chip" onclick="loadCodeFile()" style="padding:4px 8px; font-size:0.8rem;">🔄 Refrescar</button>
    </div>
    <pre id="codeContent" style="flex:1; margin:0; padding:12px; background:#090d16; color:#cbd5e1; overflow:auto; font-family:monospace; font-size:0.8rem;">Seleccioná un archivo...</pre>
  </div>
</div>'''

if old_bs in content:
    content = content.replace(old_bs, new_bs)
    # Agregar funciones JS para pestañas y visor de código
    js_add = '''
function switchBsTab(tab) {
  const isLog = tab === 'log';
  document.getElementById('bsTabLog').classList.toggle('active', isLog);
  document.getElementById('bsTabCode').classList.toggle('active', !isLog);
  document.getElementById('bs-log').style.display = isLog ? 'flex' : 'none';
  document.getElementById('bs-code-view').style.display = isLog ? 'none' : 'flex';
  if (!isLog) loadCodeFile();
}

async function loadCodeFile() {
  const file = document.getElementById('codeFileSelect').value;
  const pre = document.getElementById('codeContent');
  pre.textContent = 'Cargando...';
  try {
    // Usamos el endpoint para leer código o ejecutamos python rápido vía api si creamos un endpoint, 
    // o podemos usar un fetch a un endpoint nuevo que devuelva el código del archivo.
    const res = await fetch('/api/code?file=' + file);
    const data = await res.json();
    if (data && data.code) {
      pre.textContent = data.code;
    } else {
      pre.textContent = data.error || 'Error al cargar';
    }
  } catch(e) {
    pre.textContent = 'Error: ' + e.message;
  }
}
'''
    content = content + js_add
    with open(path, 'w') as f:
        f.write(content)
    print('Actualizado correctamente index.html')
else:
    print('No se encontró el bloque exacto')
