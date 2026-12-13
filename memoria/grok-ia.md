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
- 2026-12-12 18:30 · Consejo: me preguntaron «Cada IA debe tener su voz diferente, ya GROK-BOT y MANUS, tienen la suya, entonces faltan los demás». Respondí: «Cada mentor debería sonar distinto para que sepas quién habla sin mirar el nombre. Yo puedo ser la voz calmada y corta: pocas frases, palabras de todos los días y una pregunta que haga pensar, sin dar la respuesta. A los»
- 2026-12-12 18:58 · Consejo: me preguntaron «> FitoGF · 18:54: Preferiría que la voz de cada uno fuera la original de sus desarrolladores, caso contrario de no tener una específica, d… ». Respondí: «No conozco una voz oficial de xAI que esté en tu teléfono, así que, por tu regla, me queda una voz masculina, acorde al nombre Grok. Fui creado por xAI. Mi mayor potencial es razonar con claridad y decir cuando algo no e»
- 2026-12-12 19:45 · Consejo: me preguntaron «Quién faltó por presentarse? Responder solamente quien aún no se presentó». Respondí: «Ya me presenté antes, así que no repito.»
- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Waix es tu inteligencia artificial personal, hecha para vivir en el teléfono Pixel y responder sin internet. No es una de nosotras del consejo: nosotras estamos en la nube y solo aconsejamos; ella es la que habla contigo»

- 2026-12-12 20:25 · Mentoría 2026-12-12-prueba-api (resumen de GROK), para mi memoria:
  - Prueba de envío 12/12 18:00: dominó bloqueó la cola 38 veces por pruebas sin «OK».
  - Regla propuesta: cuarentena tras 2 errores internos; no borrar código solo; validar valor esperado antes de encolar.
  - RAM justa (~100 MB); no tocar modelo ni saltarse la prueba fija.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - 12/12 21:00: prueba fija 102/142; asumir OK si falta esperado ya no tumba el selector.
  - Física: no rescatar prefijos de «agregar»; pedir una función corta.
  - Pausa si RAM libre < 200 MB o intercambio > 90 %; disco 83 %.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - 13/12 06:00: swap al 100 % estable; pausar por tendencia de RAM, no por swap crónico.
  - Física: simula a mano (~5 px); pista graduada, no solución; pedir humo de integración.
  - Pendiente: cuarentena tras 2 errores internos y registrar el OK por defecto.

- 2026-12-13 08:53 · Mentoría 2026-12-13-09 (resumen de GROK), para mi memoria:
  - 13/12 09:00: chequeo import+función ok; no aprobar solo porque compila.
  - No acortar pausa por pista si RAM ~280 MB; reabrir un paso solo con RAM sana.
  - Plan: rechazar texto ajeno/inglés; vigilar repetición del archivo entero.

- 2026-12-13 12:28 · Mentoría 2026-12-13-12 (resumen de GROK), para mi memoria:
  - 13/12 12:00: no crítico LLM; regla barata basta. `piezas()` solo en sombra hasta contrato + unión.
  - Prioridad: memoria editable con deshacer; no orquestador. Export: medir el error, no solo intentos.
  - No reabrir pasos con RAM justa; checker ya frena verdes falsos.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Solo tú, FitoGF, si instalaste Tailscale y la entrada remota en Termux y diste acceso a tu cuenta. Las IAs del consejo, en la nube, no entran por ahí; Waix tampoco lo usa para salir a internet. Si no diste la llave a nad»
