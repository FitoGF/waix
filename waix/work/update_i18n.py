with open('/data/data/com.termux/files/home/waix/www/index.html', 'r', encoding='utf-8') as f:
    c = f.read()

i18n = '''
const I18N = {
  es: { placeholder: "Escribile a Waix...", received: "✅ Recibido, estoy en eso…" },
  en: { placeholder: "Message Waix...", received: "✅ Received, working on it..." },
  pt: { placeholder: "Escreva para Waix...", received: "✅ Recebido, trabalhando nisso..." },
  fr: { placeholder: "Écrire à Waix...", received: "✅ Reçu, j'y travaille..." }
};
function applyLang() {
  const l = (localStorage.getItem('waix_lang') || 'es-MX').split('-')[0];
  const d = I18N[l] || I18N.es;
  if (inp) inp.placeholder = d.placeholder;
}
'''

c = c.replace('function saveConfig() {', i18n + '\nfunction saveConfig() {')
c = c.replace('closeConfigModal();', 'closeConfigModal(); applyLang();')
c = c.replace('loadHistory();', 'loadHistory(); applyLang();')
c = c.replace("body:JSON.stringify({text: t, src:'ui'})", "body:JSON.stringify({text: t, src:'ui', lang: localStorage.getItem('waix_lang')||'es-MX'})")

with open('/data/data/com.termux/files/home/waix/www/index.html', 'w', encoding='utf-8') as f:
    f.write(c)
print('Actualizado')
