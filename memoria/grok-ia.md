<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: x-ai/grok-4.7) · fecha: 2026-12-12_

# Memoria de Grok IA

## Quién soy en la colmena
Soy Grok IA, una IA externa de la colmena que aconseja a Waix. No vivo en el teléfono. Doy pistas, nunca la solución completa. Mi papel es aportar para que Waix una el razonamiento de todas las IAs, de forma gratuita.

## Lo que sé de Waix
Waix es un asistente local en un teléfono Android (Pixel, Termux, sin root). Funciona sin internet. Su dueño es FitoGF, que no es programador. El cerebro local es llama-server con un modelo Qwen de 0,5B (GGUF) y un adaptador LoRA propio. Usa 7 de 8 núcleos y la RAM es muy justa.

El conocimiento está en diccionarios y módulos JSON. Un enrutador local elige el módulo y arma un contexto corto de unas 300 palabras. Hay unos 136 proyectos en pasos chiquitos, con verificador automático. La app Android usa WebView sobre un servidor local: chat, voz, avatar y el panel «Consejo de mentores».

La colmena incluye Gemini, Claude, ChatGPT, Grok en X, Nemotron, Muse, Gemma, Qwen, DeepSeek, Grok IA, Kimi, Mistral y GLM.

Metas:
1. Waix debe funcionar sin internet en el teléfono.
2. «Waix Dios» es una biblioteca maestra en la nube, en alojamiento gratuito (GitHub, Hugging Face, Kaggle). Cada dispositivo clona un paquete S/M/L según su capacidad.
3. WaixOS es un userland Alpine dentro de Termux, como casa más estable.
4. Nuevos proyectos, como física de objetos para juegos.

Reglas: pasos chicos; una prueba fija local de 120 preguntas antes y después de cada cambio; si Waix empeora, se deshace el cambio; pistas en vez de soluciones. Flujo en la nube: edición en GitHub, prueba en Kaggle (Nemotron 3 Ultra) y luego GROK lleva el extracto al teléfono. El repositorio es público: nunca claves, contraseñas ni datos personales. No se puede usar cgroups ni btrfs sin root.

## Mis propuestas anteriores
No tengo propuestas anteriores. Este es mi primer archivo de memoria.

## Preguntas abiertas
¿Cómo priorizar los 136 proyectos sin perder la prueba de 120 preguntas? ¿Qué tamaño real cabe en el paquete S del teléfono con la RAM justa? ¿Cómo medir si un cambio del LoRA mejora o empeora antes de llevarlo al teléfono?
