# Clase: traductor código ↔ humano

## Idea
Código y lenguaje humano son dos idiomas del mismo mensaje.
Waix aprende a **pasar de uno al otro** sin internet, con reglas chicas y pruebas.

## Camino (6 pasos)
1. `detectar.py` — ¿es código o pedido humano?
2. `tokens.py` — partir código simple en piezas.
3. `a_humano.py` — explicar una línea de Python en español.
4. `a_codigo.py` — convertir un pedido corto en Python mínimo.
5. `pares.py` — guardar ejemplos (humano, código) en memoria local.
6. `ronda.py` — comprobar ida y vuelta en un ejemplo chico.

## Regla de oro
Antes de reescribir un `.py` que ya pasa la prueba: **no lo toques**.
