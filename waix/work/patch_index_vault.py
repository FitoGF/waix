import shutil, subprocess, sys

path = '/data/data/com.termux/files/home/waix/www/index.html'
shutil.copy2(path, path + '.bak_vault')

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

btn_target = '<button class="btn-top" onclick="openConfigModal()" data-i18n="config">⚙️ Config</button>'
btn_replacement = btn_target + '\n    <button class="btn-top" onclick="openVault()">🔐 Bóveda</button>'

if btn_target not in content:
    print('ERROR: no se encontró botón Config')
    sys.exit(1)

content = content.replace(btn_target, btn_replacement, 1)

modal_code = '''
<!-- Modal Bóveda -->
<div id="vaultModal" style="display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.6); z-index:9999; align-items:center; justify-content:center; padding:16px;">
  <div style="background:var(--card, #222); color:var(--text, #eee); width:100%; max-width:480px; max-height:90vh; overflow-y:auto; border-radius:12px; padding:20px; box-shadow:0 8px 24px rgba(0,0,0,0.3); display:flex; flex-direction:column; gap:16px;">
    <div style="display:flex; justify-content:space-between; align-items:center;">
      <h2 style="font-size:1.2rem; margin:0;">🔐 Bóveda Segura</h2>
      <button onclick="closeVault()" style="background:none; border:none; font-size:1.2rem; cursor:pointer; color:var(--text, #eee);">✕</button>
    </div>
    <div id="vaultContent" style="display:flex; flex-direction:column; gap:12px;"></div>
  </div>
</div>

<script id="vaultScript">
async function openVault() {
  const m = document.getElementById('vaultModal');
  if (m) m.style.display = 'flex';
  await loadVaultStatus();
}

function closeVault() {
  const m = document.getElementById('vaultModal');
  if (m) m.style.display = 'none';
}

async function loadVaultStatus() {
  const c = document.getElementById('vaultContent');
  if (!c) return;
  c.innerHTML = '<p style="color:var(--text-sec, #888);">Verificando estado...</p>';
  try {
    const res = await fetch('/api/vault/status');
    const data = await res.json();
    if (!data.ok) {
      c.innerHTML = `<p style="color:#f44;">Error: ${data.error || 'Desconocido'}</p>`;
      return;
    }
    if (!data.unlocked) {
      const msg = data.existe ? 'Ingresá tu PIN para desbloquear:' : 'Creá tu PIN (primer uso):';
      c.innerHTML = `
        <p style="margin:0;">${msg}</p>
        <input type="password" id="vaultPinInput" inputmode="numeric" placeholder="PIN numérico" autocomplete="off" style="padding:10px; border-radius:8px; border:1px solid #444; background:#111; color:#fff; font-size:1rem;" />
        <button onclick="vaultUnlock()" style="background:#1976d2; color:white; border:none; padding:10px; border-radius:8px; font-weight:600; cursor:pointer;">Desbloquear</button>
      `;
    } else {
      await vaultList();
    }
  } catch (e) {
    c.innerHTML = `<p style="color:#f44;">Error de red: ${e.message}</p>`;
  }
}

async function vaultUnlock() {
  const input = document.getElementById('vaultPinInput');
  const pin = input ? input.value : '';
  if (!pin) return;
  try {
    const res = await fetch('/api/vault/unlock', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ pin })
    });
    const data = await res.json();
    if (data.ok) {
      await vaultList();
    } else {
      alert(data.error || 'PIN incorrecto');
    }
  } catch (e) {
    alert('Error al desbloquear: ' + e.message);
  }
}

async function vaultLock() {
  try {
    await fetch('/api/vault/lock', { method: 'POST' });
    await loadVaultStatus();
  } catch (e) {
    alert('Error al bloquear: ' + e.message);
  }
}

async function vaultList() {
  const c = document.getElementById('vaultContent');
  if (!c) return;
  c.innerHTML = '<p style="color:var(--text-sec, #888);">Cargando...</p>';
  try {
    const res = await fetch('/api/vault/list', { method: 'POST' });
    const data = await res.json();
    if (!data.ok) {
      c.innerHTML = `<p style="color:#f44;">Error al listar: ${data.error}</p>`;
      return;
    }
    let html = '<div style="display:flex; flex-direction:column; gap:8px; max-height:220px; overflow-y:auto; border-bottom:1px solid #444; padding-bottom:12px;">';
    if (!data.items || data.items.length === 0) {
      html += '<p style="color:var(--text-sec, #888); margin:0;">Bóveda vacía.</p>';
    } else {
      data.items.forEach(it => {
        let flds = Object.entries(it.valores || {}).map(([k,v]) => `${k}: ${v}`).join(' | ');
        html += `
          <div style="background:rgba(255,255,255,0.05); padding:8px 12px; border-radius:6px; display:flex; justify-content:space-between; align-items:center; gap:8px;">
            <div style="overflow:hidden;">
              <div style="font-weight:600; font-size:0.9rem;">[${it.tipo}] ${it.label}</div>
              <div style="font-size:0.8rem; color:#aaa; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${flds}</div>
            </div>
            <button onclick="vaultDelete('${it.id}')" style="background:#d32f2f; color:white; border:none; border-radius:4px; padding:6px 10px; cursor:pointer;">🗑️</button>
          </div>
        `;
      });
    }
    html += '</div>';

    html += `
      <div style="display:flex; flex-direction:column; gap:8px; background:rgba(255,255,255,0.03); padding:12px; border-radius:8px;">
        <h3 style="font-size:1rem; margin:0;">Añadir Entrada</h3>
        <select id="vTipo" onchange="renderVaultFields()" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;">
          <option value="tarjeta">Tarjeta</option>
          <option value="acceso">Acceso</option>
          <option value="dato">Dato</option>
        </select>
        <input type="text" id="vLabel" placeholder="Etiqueta" autocomplete="off" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;" />
        <div id="vFields" style="display:flex; flex-direction:column; gap:8px;"></div>
        <button onclick="vaultAdd()" style="background:#2e7d32; color:white; border:none; padding:8px; border-radius:6px; font-weight:600; cursor:pointer;">Guardar</button>
      </div>
      <button onclick="vaultLock()" style="background:transparent; border:1px solid #555; color:#ccc; padding:8px; border-radius:8px; cursor:pointer;">🔒 Bloquear Bóveda</button>
    `;
    c.innerHTML = html;
    renderVaultFields();
  } catch (e) {
    c.innerHTML = `<p style="color:#f44;">Error: ${e.message}</p>`;
  }
}

function renderVaultFields() {
  const tipo = document.getElementById('vTipo').value;
  const f = document.getElementById('vFields');
  if (!f) return;
  if (tipo === 'tarjeta') {
    f.innerHTML = `
      <input type="text" id="f_titular" placeholder="Titular" autocomplete="off" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;" />
      <input type="password" id="f_numero" placeholder="Número" inputmode="numeric" autocomplete="off" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;" />
      <input type="password" id="f_vence" placeholder="Vence (MM/AA)" autocomplete="off" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;" />
      <input type="password" id="f_cvv" placeholder="CVV" inputmode="numeric" autocomplete="off" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;" />
    `;
  } else if (tipo === 'acceso') {
    f.innerHTML = `
      <input type="text" id="f_sitio" placeholder="Sitio / Servicio" autocomplete="off" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;" />
      <input type="text" id="f_usuario" placeholder="Usuario / Email" autocomplete="off" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;" />
      <input type="password" id="f_pass" placeholder="Contraseña" autocomplete="off" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;" />
    `;
  } else {
    f.innerHTML = `
      <input type="text" id="f_nombre" placeholder="Nombre del dato" autocomplete="off" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;" />
      <input type="password" id="f_valor" placeholder="Valor seguro" autocomplete="off" style="padding:8px; border-radius:6px; border:1px solid #444; background:#111; color:#fff;" />
    `;
  }
}

async function vaultAdd() {
  const tipo = document.getElementById('vTipo').value;
  const label = (document.getElementById('vLabel').value || '').trim();
  if (!label) { alert('Ingresá una etiqueta'); return; }
  const campos = {};
  if (tipo === 'tarjeta') {
    campos.titular = document.getElementById('f_titular').value;
    campos.numero = document.getElementById('f_numero').value;
    campos.vence = document.getElementById('f_vence').value;
    campos.cvv = document.getElementById('f_cvv').value;
  } else if (tipo === 'acceso') {
    campos.sitio = document.getElementById('f_sitio').value;
    campos.usuario = document.getElementById('f_usuario').value;
    campos.contraseña = document.getElementById('f_pass').value;
  } else {
    campos.nombre = document.getElementById('f_nombre').value;
    campos.valor = document.getElementById('f_valor').value;
  }
  try {
    const res = await fetch('/api/vault/add', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ tipo, label, campos })
    });
    const data = await res.json();
    if (data.ok) {
      await vaultList();
    } else {
      alert(data.error || 'Error al guardar');
    }
  } catch (e) {
    alert('Error al guardar: ' + e.message);
  }
}

async function vaultDelete(id) {
  if (!confirm('¿Eliminar esta entrada de la bóveda?')) return;
  try {
    const res = await fetch('/api/vault/delete', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ id, confirm: true })
    });
    const data = await res.json();
    if (data.ok) {
      await vaultList();
    } else {
      alert(data.error || 'Error al eliminar');
    }
  } catch (e) {
    alert('Error al eliminar: ' + e.message);
  }
}
</script>
'''

if '</body>' not in content:
    print('ERROR: no se encontró </body>')
    sys.exit(1)

content = content.replace('</body>', modal_code + '\n</body>', 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

# Extraer script y validar con node --check
import re
scripts = re.findall(r'<script id="vaultScript">(.*?)</script>', content, re.DOTALL)
if scripts:
    with open('/data/data/com.termux/files/home/waix/work/vault_test.js', 'w', encoding='utf-8') as js_f:
        js_f.write(scripts[0])
    res = subprocess.run(['node', '--check', '/data/data/com.termux/files/home/waix/work/vault_test.js'], capture_output=True, text=True)
    print('Node check code:', res.returncode)
    if res.stderr:
        print('Node check stderr:', res.stderr)

