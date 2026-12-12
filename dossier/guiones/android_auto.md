# android_auto — Android Auto: Waix útil al manejar
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (2/2 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir comandos de voz "navegar a <lugar>" y "reproducir <canción>" con confirmación por voz, sin tocar pantalla.
- Componentes: `modo_auto.py`, `seguro_auto.py`, `voz.py` (Edge TTS local), Android Auto `CarAppService` (ya integrado en app).
- Pasos para el modelo local de 0,5B:
  1. Añadir `parsear_comando(texto) -> dict`: extrae acción ("navegar", "reproducir", "llamar") y objetivo; devuelve `{'accion':..., 'objetivo':...}` o `None`.
  2. Añadir `confirmar_voz(accion, objetivo) -> str`: genera frase "¿Navegar a casa? Di sí o no.".
  3. Añadir `ejecutar_auto(accion, objetivo) -> bool`: usa `seguro_auto.es_seguro_en_auto`; si True, lanza `intent` correspondiente (geo:, tel:, media); devuelve éxito.
  4. Integrar en `respuesta_corta`: si detecta comando de voz, usa `parsear_comando` → `confirmar_voz` → espera confirmación (sí/no) → `ejecutar_auto`.
  5. Añadir `modo_conduciendo() -> bool`: detecta `UiModeManager.MODE_TYPE_CAR` o Bluetooth del coche; activa modo auto automático.
- Pruebas:
  - `parsear_comando("navegar a trabajo")` → `{'accion':'navegar','objetivo':'trabajo'}`.
  - `confirmar_voz('navegar','casa')` → contiene "¿Navegar a casa?".
  - `ejecutar_auto('navegar','casa')` con mock intent → True.
  - `modo_conduciendo()` con mock → True/False.
- Criterio de terminado: FitoGF activa "Modo Auto" en app; al decir "Waix, navegar a casa" responde por voz y abre Maps; botón "Desactivar" en pantalla del coche.
- Riesgos y cómo evitarlos: No llamar APIs de Google sin internet → usar `intent` genéricos; voz offline con Edge TTS ya cacheado; limitar a 15 palabras; no usar GPS directo (lo hace Maps).

