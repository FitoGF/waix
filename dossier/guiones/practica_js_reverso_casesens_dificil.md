# practica_js_reverso_casesens_dificil — Práctica difícil (JS): reverso exacto respetando mayúsculas
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir test de propiedad (quickcheck) que verifique `reverso(reverso(s)) == s` para 1000 strings aleatorios Unicode; integrar en CI.
- Componentes: `reverso_exacto.js`, `test_reverso_prop.js`, `package.json` (script `test:prop`).
- Pasos para el modelo local de 0,5B:
  1. `test_reverso_prop.js`: genera 1000 strings aleatorios (longitud 0-50, Unicode BMP), para cada uno `const r = reverso(s); const rr = reverso(r); if (rr !== s) { console.error('FAIL', s, r, rr); process.exit(1); }`.
  2. Añadir `"test:prop": "node test_reverso_prop.js"` en `package.json`.
  3. Test: `npm run test:prop` → exit 0.
  4. Test de regresión: string con surrogates, emojis, RTL → pasa.
  5. Benchmark: 1000 iteraciones <2 s.
- Pruebas: `node reverso_exacto.js "Hola"` → `"aloH"`; `node test_reverso_prop.js` → sin errores.
- Criterio de terminado: Script `test:prop` pasa en CI local; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → strings cortos; batería → 2 s totales; sin internet → Node local.

