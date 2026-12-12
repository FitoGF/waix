# practica_emergencia_js_reverso — Práctica (javascript): invertir una palabra
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir soporte a stdin (pipe) y flag `--upper`/`--lower`; exponer como `waix:reverso` en la app.
- Componentes: `reverso.js`, `app/shell.py`, `app/commands.py`.
- Pasos para el modelo local de 0,5B:
  1. Modificar `reverso.js`: `const input = process.argv[2] || require('fs').readFileSync(0,'utf-8').trim(); const rev = input.split('').reverse().join(''); if(process.argv.includes('--upper')) console.log(rev.toUpperCase()); else if(process.argv.includes('--lower')) console.log(rev.toLowerCase()); else console.log(rev);`.
  2. Función `reverso_js(texto, flags=[])` en `shell.py` que llama a `node reverso.js [texto] [flags...]`.
  3. Comando `reverso` en `commands.py` con args `[texto] [--upper|--lower]`.
  4. Test: `node reverso.js hola` → `aloh`; `echo hola | node reverso.js` → `aloh`; `node reverso.js hola --upper` → `ALOH`.
  5. Test de regresión: string 1 MB → <500 ms.
- Pruebas: `reverso_js("hola")` → `"aloh"`; `reverso_js("hola",["--upper"])` → `"ALOH"`.
- Criterio de terminado: Comando `waix:reverso hola --upper` en la app muestra "ALOH"; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → Node streamea; batería → proceso corto; sin internet → Node local.

