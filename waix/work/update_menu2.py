import os

html_path = os.path.expanduser("~/waix/www/index.html")
with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

old_header = '''  <div class="top-actions">
    <button class="btn-top" onclick="toggleLiveMode()" id="btnLive">🎙️ Live</button>
    <button class="btn-top" onclick="openConfigModal()" data-i18n="config">⚙️ Config</button>
    <button class="btn-top" onclick="openVault()">🔐 Bóveda</button>
    <button class="btn-top" onclick="openCuentas()">👤 Cuentas</button>
    <button class="btn-top" onclick="location.reload()" data-i18n="reload">🔄 Recargar</button>
    <button class="btn-top" id="btnBs" onclick="toggleBackstage()" data-i18n="backstage">🎭 Backstage</button>
  </div>'''

new_header = '''  <div class="top-actions">
    <button class="btn-top" onclick="openConfigModal()" data-i18n="config">⚙️ Config</button>
    <div class="dropdown" style="position: relative; display: inline-block;">
      <button class="btn-top" onclick="toggleMenuDropdown()">☰ Menú</button>
      <div id="topDropdownContent" style="display: none; position: absolute; right: 0; background: var(--card); border: 1px solid var(--border); border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.3); z-index: 100; min-width: 140px; padding: 6px; flex-direction: column; gap: 4px;">
        <button class="btn-top" onclick="toggleLiveMode(); toggleMenuDropdown();" id="btnLive" style="width: 100%%; text-align: left;">🎙️ Live</button>
        <button class="btn-top" onclick="openVault(); toggleMenuDropdown();" style="width: 100%%; text-align: left;">🔐 Bóveda</button>
        <button class="btn-top" onclick="openCuentas(); toggleMenuDropdown();" style="width: 100%%; text-align: left;">👤 Cuentas</button>
        <button class="btn-top" id="btnBs" onclick="toggleBackstage(); toggleMenuDropdown();" data-i18n="backstage" style="width: 100%%; text-align: left;">🎭 Backstage</button>
      </div>
    </div>
    <button class="btn-top" onclick="location.reload()" data-i18n="reload">🔄 Recargar</button>
  </div>'''

if old_header in html:
    html = html.replace(old_header, new_header)
    print("Reemplazo OK")
else:
    print("ERROR: old_header no encontrado")

dropdown_script = '''
<script>
function toggleMenuDropdown() {
  const d = document.getElementById('topDropdownContent');
  if (!d) return;
  d.style.display = d.style.display === 'flex' ? 'none' : 'flex';
}
window.addEventListener('click', function(e) {
  if (!e.target.closest('.dropdown')) {
    const d = document.getElementById('topDropdownContent');
    if (d) d.style.display = 'none';
  }
});
</script>
</body>
'''

if "</body>" in html and "toggleMenuDropdown" not in html:
    html = html.replace("</body>", dropdown_script)
    print("Script agregado OK")

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)
