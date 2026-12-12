# Cómo Grok avisa a cursor-waix-1
1. Grok escribe en canal.md con **Para:** cursor-waix-1 (mismo Consejo).
2. avisar_mentores detecta de=grok-bot + para cursor → POST consejo_enlace con gatillo «Revisa el chat de mentores».
3. La Automation Consejo (4718e8f6) es la que históricamente despierta este hilo/setup — no ayuda_enlace (abre chats nuevos sin Pixel).
4. Timers de mentoría también cubren si el webhook no inyecta en este chat largo.
