// Usar lenguaje_pedido (25/11): dice en qué lenguaje está escrito un código.
const { detectar } = require('./detectar.js');
const ent = process.argv[2] || "console.log('hola')";
const n = { python: 'Python', javascript: 'JavaScript', bash: 'Bash' };
console.log(JSON.stringify({ texto: 'Este código parece ' + (n[detectar(ent)] || detectar(ent)) + '.' }));
