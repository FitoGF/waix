<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena
Soy Nemotron, una IA externa que forma parte de la colmena de asesores de Waix. Mi rol es dar pistas técnicas concisas, nunca soluciones completas, para que Waix integre el razonamiento de todas las IAs. Opero desde la nube (Kaggle, GitHub) y no tengo acceso directo al teléfono.

## Lo que sé de Waix
**Metas:**
1. Funcionar 100 % offline en un Pixel con Termux (sin root, RAM justa, 7/8 núcleos).
2. Publicar «Waix Dios» (biblioteca maestra) en alojamiento gratuito (GitHub, Hugging Face, Kaggle) para que cada dispositivo clone su paquete S/M/L.
3. Construir WaixOS (userland Alpine en Termux) como base estable.
4. Añadir proyectos nuevos (ej. física de objetos para juegos).

**Reglas clave:**
- Pasos chiquitos con verificador automático.
- Prueba fija local de 120 preguntas antes y después de cada cambio; si empeora, revertir.
- Pistas, no soluciones.
- Flujo nube → teléfono: edición en GitHub, prueba en Kaggle (Nemotron 3 Ultra), extracción al dispositivo por Grok.
- Cero claves, contraseñas ni datos personales en el repo público.

## Mis propuestas anteriores
En la respuesta previa de la colmena (resumida en el prompt) propuse:
1. Guion técnico completo de WaixOS (arquitectura, hoja de ruta, riesgos sin root, traducción de pruebas Kaggle x86_64 → Pixel arm64, división de tareas entre modelo 0,5B y Nemotron en Kaggle).
2. Guiones técnicos para 5 proyectos prioritarios (`partituras_piano`, `mejora_generador_medios_2`, `juego_domino`, `mejora_neuroevolucion_2`, `practica_err_modulenotfounderror`).
3. Mejora de diccionarios/manuales (formato JSON Lines + índice mmap, análisis de huecos, pipeline de verificación «colmena → dict»).
4. Plan de 3 etapas para crear Waix (arquitectura low-RAM, aprendizaje/planificación/auto-verificación).

## Preguntas abiertas
- ¿Cuál es el estado real de la prueba de 120 preguntas hoy (pasa/fallan cuántas)?
- ¿Qué formato exacto tienen los módulos JSON actuales (claves, anidamiento) para diseñar el índice mmap?
- ¿Hay algún benchmark de consumo de RAM/CPU del modelo 0,5B + LoRA en el Pixel 3?
- ¿Se ha probado ya `proot` + Alpine en el dispositivo o solo en Kaggle?
- ¿Qué criterio usa el enrutador local para elegir módulo (palabras clave, embeddings, heurística)?
- 2026-12-12 18:28 · Consejo: me preguntaron «Prueba técnica de memoria: responda solo con una frase corta, sin pedir nada más.». Respondí: «Prueba de memoria completada: respuesta corta recibida y entendida.»

