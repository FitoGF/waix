# avatar_2 — Avatar 2: el avatar usa anatomía y física
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir física de cabello/ropa (partículas simples) y sincronización labial mejorada con fonemas.
- Componentes: `limites.py`, `mirar.py`, `saludo.py`, `caras.py`, `fisica.py` (nuevo, reusa `b5_fisica.py` de `bases_3d`), `voz.py` (fonemas).
- Pasos para el modelo local de 0,5B:
  1. Crear `fisica.py`: `particulas_cabello(n=20, largo=30) -> list[dict]` cada una con `x,y,vx,vy`; `paso_cabello(particulas, dt, viento_x)` actualiza con gravedad + arrastre + viento.
  2. Crear `fonemas.py`: `fonema_a_abertura(fonema) -> float` mapea vocales (a=1.0, e=0.8, i=0.4, o=0.7, u=0.3) y consonantes=0.1.
  3. Modificar `boca.py` (o crear `labios.py`): `abertura_fonema(texto, fonemas_lista) -> list[float]` usa `voz.fonemizar` (ya existe) + `fonema_a_abertura`.
  4. Integrar en `avatar.js` (app): bucle `requestAnimationFrame` llama `paso_cabello` y actualiza vértices de cabello; `hablar` usa `abertura_fonema` para morph targets.
  5. Añadir en `index_app.html`: slider "Viento" (0-1) y "Expresividad" (0.5-1.5) que multiplican abertura.
- Pruebas:
  - `particulas_cabello(5,10)` → lista de 5 dicts con claves correctas.
  - `paso_cabello` con `dt=0.016, viento_x=0.5` → x aumenta.
  - `fonema_a_abierta('a')` → 1.0; `'p'` → 0.1.
  - `abertura_fonema('hola', ['o','l','a'])` → lista 3 floats.
- Criterio de terminado: FitoGF en app ve avatar con cabello que reacciona a slider "Viento"; al hablar, boca sigue fonemas (no solo RMS); botón "Reset físico" reinicia partículas.
- Riesgos y cómo evitarlos: Partículas → máx 30, `dt` fijo 16ms; fonemas offline (ya en `voz.py`); WebGL en WebView → probar en Pixel; bajar FPS si batería <20%.

