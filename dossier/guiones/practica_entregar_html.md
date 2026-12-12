# practica_entregar_html — Práctica: entregar el archivo HTML, no un plan
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Validador HTML5 mínimo (doctype, html, head, body) con `html5lib`; botón "Validar HTML" en editor.
- Componentes: `pagina.html` (ejemplo), `validador_html.py`, `app/lint.py`, `requirements.txt` (+`html5lib`).
- Pasos para el modelo local de 0,5B:
  1. Función `validar_html5(contenido: str) -> tuple[bool, list[str]]` que parsea con `html5lib` y chequea presencia de `<!DOCTYPE html>`, `<html>`, `<head>`, `<body>`.
  2. Devolver `(True, [])` o `(False, ["falta <head>", ...])`.
  3. Endpoint `/lint/html` en `app/api.py` que usa la función.
  4. UI: botón "Validar HTML" llama al endpoint, muestra lista de errores.
  5. Test: `pagina.html` válido → ok; `<div>hola</div>` → 4 errores.
- Pruebas: `validar_html5("<!DOCTYPE html><html><head></head><body></body></html>")` → `(True, [])`; `validar_html5("<p>hola</p>")` → `(False, ["falta <!DOCTYPE html>", "falta <html>", "falta <head>", "falta <body>"])`.
- Criterio de terminado: Botón "Validar HTML" en la app detecta errores en <500 ms; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → `html5lib` ~2 MB; batería → solo bajo demanda; sin internet → lib local.

