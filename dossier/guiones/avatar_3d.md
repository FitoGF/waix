# avatar_3d — Avatar 3D de Waix: se mueve, parpadea y habla con la voz local (offline)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (6/6 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Optimizar RAM (geometry instancing), añadir gestos de manos (saludar, apuntar) y modo "sueño" (parpadeo lento + flotar).
- Componentes: `index.html`, `avatar.js`, `animacion.js`, `boca.js`, `hablar.js`, `three.min.js` (local), `index_app.html` (iframe).
- Pasos para el modelo local de 0,5B:
  1. En `avatar.js`: `crearAvatar()` usa `InstancedMesh` para ojos, dientes, accesorios (reduce draw calls); `dispose()` limpia geometries/textures al cerrar iframe.
  2. Crear `gestos.js`: `saludar(t) -> {hombro, codo, muneca}` (0-1), `apuntar(objetivo) -> {hombro, codo, muneca}`; usa IK simple 2 huesos.
  3. Crear `sueno.js`: `bucle_sueno(t) -> {parpadeo, flotar_y, balanceo}`: parpadeo cada 4-6s (duración 0.3s), flotar `sin(t*0.5)*0.02`, balanceo `sin(t*0.3)*2°`.
  4. En `hablar.js`: si `avatar.modo === 'sueno'`, ignora `hablar` salvo comando "despertar".
  5. En `index_app.html`: botones "Saludar", "Apuntar", "Dormir/Despertar" envían `postMessage` al iframe.
- Pruebas:
  - `InstancedMesh` count >1 → `renderer.info.memory.geometries` no crece al recrear avatar.
  - `saludar(0.5)` → ángulos en rango anatómico.
  - `bucle_sueno(10)` → parpadeo ≈0, flotar ≈0.
  - `postMessage` recibido en iframe → avatar reacciona.
- Criterio de terminado: FitoGF en app (pestaña Avatar 3D) tiene botones gestos; modo sueño automático tras 30s sin interacción; RAM <150 MB (ver en Backstage).
- Riesgos y cómo evitarlos: `three.min.js` 600 KB → ya en `~/waix/www/`; `InstancedMesh` requiere WebGL2 (Pixel lo tiene); limpiar en `window.onunload`; suspender animación si iframe oculto.

