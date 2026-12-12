import os

path = os.path.expanduser('~/waix/www/index.html')
with open(path, 'r', encoding='utf-8') as f:
    html = f.read()

old_block = '''const I18N = {
  es: { placeholder: "Escribile a Waix...", received: "✅ Recibido, estoy en eso…" },
  en: { placeholder: "Message Waix...", received: "✅ Received, working on it..." },
  pt: { placeholder: "Escreva para Waix...", received: "✅ Recebido, trabalhando nisso..." },
  fr: { placeholder: "Écrire à Waix...", received: "✅ Reçu, j\'y travaille..." }
};
function applyLang() {
  const l = (localStorage.getItem('waix_lang') || 'es-MX').split('-')[0];
  const d = I18N[l] || I18N.es;
  if (inp) inp.placeholder = d.placeholder;
}'''

new_block = '''const I18N = {
  es: {
    placeholder: "Escribile a Waix...",
    received: "✅ Recibido, estoy en eso…",
    queued: "⏳ En cola…",
    reload: "🔄 Recargar",
    backstage: "🎭 Backstage",
    config: "⚙️ Config",
    hive: "🐝 Colmena",
    clear: "🧹 Limpiar chat",
    history: "📜 Historial",
    speak: "🗣️ Hablar"
  },
  en: {
    placeholder: "Message Waix...",
    received: "✅ Received, working on it...",
    queued: "⏳ Queued...",
    reload: "🔄 Reload",
    backstage: "🎭 Backstage",
    config: "⚙️ Config",
    hive: "🐝 Hive",
    clear: "🧹 Clear chat",
    history: "📜 History",
    speak: "🗣️ Speak"
  },
  pt: {
    placeholder: "Escreva para Waix...",
    received: "✅ Recebido, trabalhando nisso...",
    queued: "⏳ Na fila…",
    reload: "🔄 Recarregar",
    backstage: "🎭 Backstage",
    config: "⚙️ Config",
    hive: "🐝 Colmeia",
    clear: "🧹 Limpar chat",
    history: "📜 Histórico",
    speak: "🗣️ Falar"
  },
  fr: {
    placeholder: "Écrire à Waix...",
    received: "✅ Reçu, j\'y travaille...",
    queued: "⏳ En file d\'attente…",
    reload: "🔄 Recharger",
    backstage: "🎭 Backstage",
    config: "⚙️ Config",
    hive: "🐝 Essaim",
    clear: "🧹 Effacer le chat",
    history: "📜 Historique",
    speak: "🗣️ Parler"
  }
};
function applyLang() {
  const l = (localStorage.getItem('waix_lang') || 'es-MX').split('-')[0];
  const d = I18N[l] || I18N.es;
  if (inp) inp.placeholder = d.placeholder;
  document.querySelectorAll("[data-i18n]").forEach(e => {
    const v = d[e.dataset.i18n];
    if (v) e.textContent = v;
  });
}'''

assert old_block in html, "old_block no encontrado"
html = html.replace(old_block, new_block, 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(html)
print("Reemplazo OK")
