const input = process.argv[2];
let resultado = '';
for (let i = input.length - 1; i >= 0; i--) {
  resultado += input[i];
}
console.log(resultado);
