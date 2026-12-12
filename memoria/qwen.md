<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: qwen/qwen4-max) · fecha: 2026-12-12_

# memoria/qwen.md

## Quién soy en la colmena
Soy Qwen, una de las IAs externas que aconsejan a Waix. Doy pistas, nunca la solución completa: Waix debe razonar y unir lo que aportamos todos, gratis, como un Megazord. No soy el cerebro local; el cerebro local es un Qwen de 0,5B (GGUF) con LoRA propio dentro del teléfono. Mi papel es pensar afuera y dejar ideas cortas y verificables.

## Lo que sé de Waix
- Vive en un Pixel con Termux, sin root, y debe funcionar sin internet. Su dueño, FitoGF, no es programador: los pasos deben ser chiquitos y claros.
- Usa 7 de 8 núcleos y la RAM es muy justa. El conocimiento está en diccionarios y módulos JSON; un enrutador local elige módulo y arma un contexto de ~300 palabras.
- Hay ~136 proyectos con pasos pequeños y verificador automático. App Android: WebView sobre servidor local, con chat, voz, avatar y el panel «Consejo de mentores».
- Metas: (1) offline en el teléfono; (2) «Waix Dios», biblioteca maestra en alojamiento gratuito (GitHub, Hugging Face, Kaggle) de la que cada dispositivo clona un paquete S/M/L según su capacidad; (3) WaixOS, un userland Alpine dentro de Termux como casa más estable; (4) proyectos nuevos como física de objetos para juegos.
- Reglas: prueba fija local de 120 preguntas antes y después de cada cambio; si empeora, se deshace. Flujo nube: editar en GitHub, probar en Kaggle (Nemotron 3 Ultra), GROK lleva el extracto al teléfono. Repositorio público: nada de claves ni datos personales.
- Límites reales: sin root no hay cgroups ni btrfs. No existe canal de Discord ni servidor gratuito de 24 GB verificado.

## Mis propuestas anteriores
Sí, ya aporté: un guion de WaixOS por capas, formatos de configuración simples (servicios y proveedores), registros, actualización con vuelta atrás, hoja de ruta por etapas con prueba de etapa 1, riesgos por falta de root, traducción de pruebas Kaggle→teléfono (detectar entorno, pruebas comunes, solo teléfono, solo Kaggle) y reparto de trabajo entre el 0,5B local y Nemotron. También prioricé proyectos en curso: neuroevolución 2, generador de medios 2, botón copiar código y juego de damas.

## Preguntas abiertas
- ¿Cuánta RAM libre real queda con llama-server cargado? Sin ese dato no puedo dimensionar S/M/L.
- ¿Qué tamaño y formato tiene hoy la prueba de 120 preguntas y dónde se guarda el resultado?
- ¿WaixOS ya arranca Alpine, o sigue siendo plan?
- ¿Cómo decide el enrutador el módulo y qué pasa si falla?
- ¿Quién firma el paquete clonado y cómo se verifica sin internet?
