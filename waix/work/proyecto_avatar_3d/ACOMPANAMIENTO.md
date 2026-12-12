# Acompañamiento avatar_3d (mentor cursor-waix-1)

Meta: terminar el proyecto con pistas. Waix escribe el código.

## Paso 2 — avatar.js (AHORA)
Checklist crearAvatar():
1. Primera línea = código JS real (nunca `{` de plan JSON).
2. Scene + PerspectiveCamera + WebGLRenderer({canvas:#avatar, antialias:true}).
3. HemisphereLight y DirectionalLight.
4. Group con: cabeza(Sphere), torso(Cylinder|Capsule), cuello, 2 brazos, pelo, 2 ojos, 2 cejas, boca.
5. Boca achatada: scale (1, 0.2, 0.5).
6. return {escena, camara, render, grupo, cabeza, torso, ojos:[...], boca}.
Hay un esqueleto con TODO en avatar.js — complete cada TODO.

## Paso 3 — animacion.js (después del 2)
Funciones puras: aperturaOjo(t), y una que aplique al mesh. Pista cuando llegue el pedido.

## Paso 4 — boca.js
volumenRMS + aperturaBoca(vol).

## Paso 5 — hablar.js
fetch POST /api/voz y animar con av.

## Paso 6 — index_app.html (copia)
iframe#avatarWaix → /work/avatar...

Al cerrar el proyecto: informe de optimización (dónde se trabó: plan JSON, cortes, etc.).
