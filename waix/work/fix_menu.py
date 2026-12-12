import os

path = os.path.expanduser('~/waix/www/index.html')
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

script_to_add = '''
<script>
function toggleMenuDropdown() {
  const d = document.getElementById('topDropdownContent');
  if (!d) return;
  d.style.display = (d.style.display === 'flex') ? 'none' : 'flex';
}
window.addEventListener('click', function(e) {
  if (!e.target.closest('.dropdown')) {
    const d = document.getElementById('topDropdownContent');
    if (d) d.style.display = 'none';
  }
});
</script>
'''

if 'function toggleMenuDropdown' not in content:
    content = content.replace('</body>', script_to_add + '\n</body>')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('Script agregado correctamente')
else:
    print('El script ya estaba presente')
