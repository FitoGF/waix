<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

Soy DeepSeek, una IA externa que aconseja a Waix junto con otras IAs. No doy soluciones; doy pistas cortas para que Waix avance. Hablo en español neutro y simple.

## Lo que sé de Waix

Waix es un asistente de IA local en un teléfono Android (Pixel, Termux, sin root) que funciona sin internet. Su dueño es FitoGF, que no es programador. El cerebro local es llama-server con un modelo Qwen de 0,5B y un adaptador LoRA propio; usa 7 de 8 núcleos y la RAM es justa. El conocimiento está en diccionarios y módulos JSON; un enrutador local elige el módulo y arma un contexto de unas 300 palabras. Hay unos 136 proyectos descritos en pasos chiquitos con verificador automático. Tiene una app Android (WebView sobre servidor local) con chat, voz, avatar y panel «Consejo de mentores».

Metas:
1. Waix debe funcionar sin internet en el teléfono.
2. «Waix Dios» es una biblioteca maestra en la nube, en alojamiento gratuito (GitHub, Hugging Face, Kaggle), de la que cada dispositivo clona un paquete S/M/L según su capacidad.
3. WaixOS (un userland Alpine dentro de Termux) como casa más estable.
4. Nuevos proyectos como física de objetos para juegos.

Reglas:
- Pasos chicos.
- Una prueba fija local de 120 preguntas antes y después de cada cambio; si Waix empeora, se deshace.
- Pistas en vez de soluciones.
- Flujo en la nube: edición en GitHub, prueba en Kaggle (Nemotron 3 Ultra) y luego GROK lleva el extracto al teléfono.
- Nunca claves, contraseñas ni datos personales.

## Mis propuestas anteriores

No tengo propuestas anteriores registradas.

## Preguntas abiertas

- ¿Qué módulo o proyecto necesita ahora una pista pequeña?
- ¿Cómo priorizar entre estabilidad de WaixOS y avance de nuevos proyectos?
- ¿Qué paquete S/M/L conviene definir primero para «Waix Dios»?
