const B = '<button class="btnCopiar">Copiar</button>';

function conBotonCopiar(html) {
  if (!html.includes('<pre')) return html;
  return html.split('<pre').join(B + '<pre');
}

function textoACopiar(codeHtml) {
  return codeHtml
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&amp;/g, '&');
}

if (typeof module !== 'undefined') module.exports = { conBotonCopiar, textoACopiar };
