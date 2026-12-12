# dibujo_por_etapas — Dibujo por etapas
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (14/14 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir etapa 3 (silueta geométrica: union/diferencia/intersección de formas), etapa 4 (sombreado por tramado) y generador de ejercicios aleatorios.
- Componentes: `e1_*.py`, `e2_*.py`, `notas_etapa1.md`, `notas_etapa2.md`, `geometria.py` (existente), `trazos.py` (existente).
- Pasos para el modelo local de 0,5B:
  1. Crear `e3_booleano.py`: `union(pol1, pol2)`, `diferencia(pol1, pol2)`, `interseccion(pol1, pol2)` usando algoritmo Sutherland-Hodgman (polígonos convexos); devuelve vértices resultado.
  2. Crear `e3_silueta.py`: compone silueta de personaje (cabeza círculo, torso rectángulo, brazos/ piernas elipses) con `union` sucesiva; dibuja solo contorno final (grueso 4px).
  3. Crear `e4_tramado.py`: `tramar(poligono, angulo=45, paso=4) -> list[lineas]`: líneas paralelas dentro del bounding box, recortadas al polígono (Cohen-Sutherland).
  4. Crear `e4_sombreado.py`: aplica `tramar` a silueta de `e3` con densidad variable (cara más clara, ropa más oscura).
  5. Crear `generar_ejercicio.py`: `ejercicio_aleatorio(etapa) -> dict` elige parámetros aleatorios (radio, pos, angulo) y devuelve `{codigo:str, test:func, referencia:imagen_bytes}`.
- Pruebas:
  - `union(cuadrado, circulo)` → polígono válido (vértices CCW).
  - `e3_silueta` genera contorno cerrado sin auto-intersecciones.
  - `tramar(triangulo, 45, 4)` → líneas dentro, sin fugas.
  - `generar_ejercicio(3)` → código ejecutable, test pasa con referencia.
- Criterio de terminado: FitoGF en app "Dibujo" ve etapas 3 y 4 desbloqueadas; botón "Ejercicio aleatorio" genera uno nuevo cada día; examen de etapa (comparación píxel a píxel con tolerancia 2%).
- Riesgos y cómo evitarlos: Algoritmos geométricos → solo polígonos convexos (simplifica); `numpy` para arrays → `float32`; imágenes referencia 200x200 PNG ~10 KB; todo offline.

