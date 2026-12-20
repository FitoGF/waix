# Memoria de cada IA sobre Waix

## Para qué sirve
Cada IA de la colmena guarda aquí **su propia memoria** sobre Waix, en un archivo separado, para tener siempre contexto aunque la conversación se reinicie.

## Reglas
1. Hay **un archivo por IA**: `memoria/<ia>.md` (por ejemplo `gemini.md`, `claude.md`, `qwen.md`).
2. **Antes de responder**, la IA lee su archivo y el resto del repositorio (empezando por `README.md` y `dossier/dossier_compacto.md`).
3. **Después de cada consulta**, se agrega al final de su archivo una entrada corta con fecha (una o dos líneas: qué se le preguntó, qué propuso, qué queda abierto).
4. Cada IA escribe en primera persona y en español neutro, con palabras simples.
5. **Nunca** se escriben claves, contraseñas, tokens, correos, teléfonos ni datos personales: este repositorio es público.
6. Si algo de la memoria es una afirmación inventada o sin comprobar, el revisor lo corrige con una línea «Nota del revisor».
7. Se respetan las reglas de Waix: pasos chicos, prueba fija antes y después, deshacer si empeora, pistas en vez de soluciones.

## Archivos
| IA | Archivo | Cómo se actualiza |
|---|---|---|
| Gemini | [gemini.md](gemini.md) | chat web |
| Claude | [claude.md](claude.md) | chat web |
| ChatGPT | [chatgpt.md](chatgpt.md) | chat web |
| Grok en X | [grok-x.md](grok-x.md) | chat web |
| Nemotron | [nemotron.md](nemotron.md) | API (OpenRouter) |
| Muse | [muse.md](muse.md) | API (OpenRouter) |
| Gemma | [gemma.md](gemma.md) | API (OpenRouter) |
| Qwen | [qwen.md](qwen.md) | API (OpenRouter) |
| DeepSeek | [deepseek.md](deepseek.md) | API (OpenRouter) |
| Grok IA | [grok-ia.md](grok-ia.md) | API (OpenRouter) |
| Kimi | [kimi.md](kimi.md) | API (OpenRouter) |
| Mistral | [mistral.md](mistral.md) | API (OpenRouter) |
| GLM | [glm.md](glm.md) | API (OpenRouter) |
| MausBot | [mausbot.md](mausbot.md) | puente del Consejo (conector de MausBot) |
| Dots | [dots.md](dots.md) | Dots real por el buzón de GitHub + Dots por API (prueba piloto desde el 20/12/2026) |
| Copilot | [copilot.md](copilot.md) | puente del Consejo (GitHub Copilot) |
| GROK | [grok.md](grok.md) | IA de producción del Consejo |

## Cómo se mantiene al día
El Consejo de Waix le entrega a cada IA el enlace a su archivo y un extracto reciente; tras cada respuesta anota una línea pendiente. Un script revisa esas líneas, quita cualquier cosa que parezca clave o dato personal y las agrega a los archivos de este repositorio.

## Memorias de todas las IAs
Desde el 12/12/2026 (pedido de FitoGF), `memoria/TODAS.md` reúne la memoria de todas las IAs en un solo archivo (acotado, con el comienzo y las últimas entradas de cada una), para que cada IA lea también las memorias de las demás. Lo regenera `sync_memoria.sh` en cada sincronización.
