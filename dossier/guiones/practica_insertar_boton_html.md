# practica_insertar_boton_html — Práctica: insertar un botón en HTML sin reescribir la página
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Herramienta `insertar_boton(html, id_destino, boton_html)` que inyecta sin reescribir todo; botón "Insertar botón" en editor HTML.
- Componentes: `base.html` (plantilla), `insertar_boton.py`, `app/api.py` (`/html/insertar`), `app/ui/editor.html`.
- Pasos para el modelo local de 0,5B:
  1. Función `insertar_boton(html: str, destino_id: str, boton: str) -> str`: usa `html5lib` para parsear, encuentra `id=destino_id`, `element.append(html5lib.parseFragment(boton))`, serializa.
  2. Endpoint `POST /html/insertar` recibe `{html, destino_id, boton}` devuelve `{html_nuevo}`.
  3. UI: panel lateral con plantillas de botón, botón "Insertar en #panel" llama al endpoint y reemplaza vista.
  4. Test: `base.html` con `<div id="panel"><button>Existente</button></div>` + botón nuevo → resultado tiene 2 botones dentro de `#panel`.
  5. Test de regresión: HTML 200 KB → <1 s.
- Pruebas: `insertar_boton('<div id="p"></div>', 'p', '<button>X</button>')` → `'<div id="p"><button>X</button></div>'`.
- Criterio de terminado: Botón "Insertar botón" en la app inyecta en <500 ms sin borrar contenido; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → parseo incremental; batería → solo bajo demanda; sin internet → `html5lib` local.

