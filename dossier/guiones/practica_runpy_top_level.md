# practica_runpy_top_level — Práctica: llamar la función aunque no sea __main__
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir `eco.py` variante que acepte argumento CLI y prueba de import vs runpy.
- Componentes: `eco.py` (existente), `eco_cli.py` (nuevo), `test_runpy.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `main(*args) -> str`: si `args` → `"LISTO " + " ".join(args)`; else `"LISTO"`.
  2. `if __name__ == "__main__": print(main(*sys.argv[1:]))` (solo en `eco_cli.py`).
  3. `test_import() -> bool`: `import eco_cli; assert eco_cli.main() == "LISTO"`.
  4. `test_runpy() -> bool`: `runpy.run_path("eco_cli.py", run_name="__main__")` captura stdout → `"LISTO\n"`.
  5. `test_runpy_args() -> bool`: `runpy.run_path("eco_cli.py", run_name="__main__", init_globals={"sys": type("S",(),{"argv":["eco","a","b"]})()})` → `"LISTO a b\n"`.
- Pruebas: 3/3 asserts pasan.
- Criterio de terminado: Botón "🏃 Runpy test" en Backstage ejecuta `test_runpy.py` y muestra "3/3 OK".
- Riesgos y cómo evitarlos: RAM — imports ligeros; batería — test <0,5 s; sin internet — local.

