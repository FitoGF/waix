# practica_parche_grande — Práctica: en un archivo grande, cambiar solo lo necesario
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Herramienta `aplicar_parche(archivo, parches: list[tuple[inicio, fin, nuevo_texto]])` que edita in-place solo líneas indicadas; backup automático.
- Componentes: `grande.py` (ejemplo), `parchear.py`, `app/api.py` (`/archivo/parchear`), `app/ui/editor.html`.
- Pasos para el modelo local de 0,5B:
  1. `aplicar_parche(ruta, parches)`: lee líneas, ordena parches por `inicio` descendente, para cada `(ini, fin, nuevo)` reemplaza `lineas[ini:fin] = nuevo.splitlines(keepends=True)`, escribe backup `.bak` y archivo nuevo.
  2. Endpoint `POST /archivo/parchear` recibe `{ruta, parches}` → `{ok, lineas_cambiadas}`.
  3. UI: editor muestra diff lateral, botón "Aplicar parches" envía al endpoint.
  4. Test: `grande.py` 80 funcs, parche `[(39,40, "def f40(x): return x*40")]` → solo línea 40 cambia, backup existe.
  5. Test de regresión: archivo 500 KB, 10 parches → <500 ms, 0 corrupciones.
- Pruebas: `aplicar_parche("grande.py", [(39,40,"def f40(x): return x*40")])` → `f40(2)==80`, resto intacto.
- Criterio de terminado: Botón "Aplicar parches" en la app edita archivo grande sin reescribirlo entero; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → línea a línea; batería → una pasada; sin internet → local.

