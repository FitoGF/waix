<!-- modulo: razonamiento -->
# Plan del módulo razonamiento (11/11/2026)

Pedido del usuario (11/11 08:26): «Continúa diciendo frases sin mucho sentido, necesita aprender sobre lógica, interiorización, concordancia y analítica».

Idea: antes de responder, entender qué se pregunta y contestar SOLO eso, con frases bien concordadas, razonamiento válido y problemas divididos en partes.

| Etapa | Tema | Respuestas | Manual |
|---|---|---|---|
| 1 | Interiorización: qué, quién, por qué, cuál; respuesta directa en 1–2 frases | r1_respuestas.md | etapa1_interiorizacion.md |
| 2 | Concordancia: género, número, tiempo verbal y sujeto | r2_respuestas.md | etapa2_concordancia.md |
| 3 | Lógica: silogismos, verdadero/falso, condicionales, contradicciones | r3_respuestas.md | etapa3_logica.md |
| 4 | Analítica: partes, comparar opciones, causa y efecto | r4_respuestas.md | etapa4_analitica.md |

- Orden estricto: una etapa se abre cuando se aprueba la anterior (estado en `estado_razonamiento.json` del proyecto).
- Corrector offline (`razon.py`): palabras obligatorias y prohibidas, largo máximo, número de oraciones, sin voseo, sin muletillas («Claro», «Entendido») y sin frases de normas pegadas fuera de tema.
- Aprobar: al menos 80 % de la serie (5 de 6).
- `ejercicios.py ver N` muestra ejercicios nuevos al azar; `practicar N` los responde con el modelo local y los corrige; `autoprueba` verifica el corrector.
- Las respuestas modelo también sirven como datos de LoRA (v3.3 las usa).
