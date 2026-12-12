function detectar(codigo) {
  if (typeof codigo !== 'string') {
    return 'bash';
  }

  const tieneDef = codigo.includes('def ');
  const tieneImport = codigo.includes('import ');
  const tienePrintSinPunto = /print\(/.test(codigo) && !/;/.test(codigo);

  if (tieneDef || tieneImport || tienePrintSinPunto) {
    return 'python';
  }

  const tieneConsoleLog = codigo.includes('console.log');
  const tieneLetConst = /\b(let|const)\b/.test(codigo);

  if (tieneConsoleLog || tieneLetConst) {
    return 'javascript';
  }

  return 'bash';
}

module.exports = { detectar };
