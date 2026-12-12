# practica_ultima_linea_sola — Práctica: la última línea va sola, sin «si es el programa principal»
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir variante `nota_mod.py` que exponga `tocar` como callable y prueba de import limpio.
- Componentes: `nota.py` (existente), `nota_mod.py` (nuevo), `test_ultima.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `nota() -> str`: return `"DO"`.
  2. `tocar() -> None`: `print(nota())`.
  3. Última línea: `tocar()` (sin `if __name__`).
  4. `test_import_limpio() -> bool`: `import nota_mod; assert not hasattr(nota_mod, '__main__')` y stdout vacío al importar.
  5. `test_ejecucion() -> bool`: `runpy.run_path("nota_mod.py")` → stdout `"DO\n"`.
- Pruebas: 2/2 asserts.
- Criterio de terminado: Botón "🎵 Nota test" en Backstage muestra "2/2 OK".
- Riesgos y cómo evitarlos: RAM — nulo; batería — test <0,2 s; sin internet — local.

