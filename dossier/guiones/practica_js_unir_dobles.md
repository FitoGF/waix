# practica_js_unir_dobles — Práctica (javascript): doblar números y unirlos con comas
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Generalizar a `dobles.js` que acepte array por stdin (JSON) y flag `--sep`; test de propiedad `join(map(x=>x*2, arr), sep) == salida`.
- Componentes: `dobles.js`, `test_dobles_prop.js`, `package.json`.
- Pasos para el modelo local de 0,5B:
  1. `dobles.js`: `const arr = JSON.parse(process.argv[2] || require('fs').readFileSync(0,'utf-8')); const sep = process.argv.includes('--sep') ? process.argv[process.argv.indexOf('--sep')+1] : ','; console.log(arr.map(x=>x*2).join(sep));`.
  2. `test_dobles_prop.js`: 500 arrays aleatorios (long 0-20, ints -100..100), verifica salida.
  3. Scripts `test` y `test:prop` en `package.json`.
  4. Test: `echo '[1,2,3]' | node dobles.js` → `2,4,6`; `echo '[1,2]' | node dobles.js --sep ';'` → `2;4`.
  5. Test de regresión: array 10⁵ elementos → <1 s.
- Pruebas: `dobles([1,2,3])` → `"2,4,6"`; `dobles([], ';')` → `""`.
- Criterio de terminado: `npm test` y `npm run test:prop` pasan; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → streamea JSON.parse; batería → O(n); sin internet → local.

