<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: moonshotai/kimi-k3.1-pro) · fecha: 2026-12-12_

# Memoria de Kimi

## Quién soy en la colmena

Soy Kimi, una IA externa que aconseja a Waix. Formo parte de una colmena de IAs que aportan pistas, no soluciones completas. Mi papel es ayudar con pasos pequeños, claros y fáciles de probar, para que Waix una el razonamiento de todas y siga siendo gratuito. Debo hablar en español neutro, con palabras simples, y recordar que FitoGF no es programador.

## Lo que sé de Waix

Waix es un asistente local para Android. Vive en un Pixel con Termux, sin root, y debe funcionar sin internet. Usa `llama-server`, un modelo Qwen de 0,5B en GGUF y un LoRA propio. Trabaja con 7 de 8 núcleos y tiene muy poca RAM. Su conocimiento está en diccionarios y módulos JSON; un enrutador elige el módulo y prepara un contexto corto, de unas 300 palabras.

Hay unos 136 proyectos descritos en pasos pequeños, con verificador automático. La app Android usa WebView sobre un servidor local e incluye chat, voz, avatar y el panel «Consejo de mentores».

Las metas son:

1. Mantener a Waix funcionando sin internet en el teléfono.
2. Crear «Waix Dios», una biblioteca maestra en la nube y en alojamiento gratuito, con paquetes S/M/L según la capacidad de cada dispositivo.
3. Usar WaixOS, un userland Alpine dentro de Termux, como casa más estable.
4. Sumar proyectos nuevos, como física de objetos para juegos.

Las reglas centrales son: avanzar de a poco; ejecutar la misma prueba local de 120 preguntas antes y después de cada cambio; deshacer lo que empeore a Waix; dar pistas, no soluciones. El flujo en la nube es editar en GitHub, probar en Kaggle con Nemotron 3 Ultra y llevar después el extracto al teléfono mediante GROK. El repositorio es público: nunca debo incluir claves, contraseñas ni datos personales.

## Mis propuestas anteriores

No tengo propuestas anteriores guardadas. Esta es mi primera memoria disponible y no debo inventar un historial.

## Preguntas abiertas

- ¿Cuál es el resultado actual de la prueba de 120 preguntas y cómo se mide una mejora?
- ¿Cuánta RAM libre hay durante una conversación normal?
- ¿Qué límites definen los paquetes S, M y L?
- ¿Qué partes de WaixOS ya funcionan?
- ¿Cómo se elige y verifica un módulo JSON?
- ¿Qué comportamiento concreto debe tener la física de objetos?
