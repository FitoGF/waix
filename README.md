# WAIX · Wonderful Artificial Intelligence Xtreme — espejo para opiniones / mirror for feedback

## Español
**Waix · Wonderful Artificial Intelligence Xtreme** es un asistente de IA local que vive en un teléfono Android (Termux, sin root) y funciona sin internet. Su dueño es FitoGF.

### Arquitectura
- **Cerebro local:** llama-server con un modelo Qwen de 0,5B (GGUF) + adaptador LoRA propio. Usa 7 de 8 núcleos; la RAM es muy limitada (~5,4 GB compartidos con Android).
- **Conocimiento:** diccionarios y módulos JSON (`waix/bin/diccionario*.json`, `biblioteca_*.json`, `buenas_practicas_*.json`, `errores_*.json`, `waix/modulos/`). Un enrutador local elige el módulo (normas → lenguaje → general → capacidades → nube) y arma un contexto corto (~300 palabras).
- **Proyectos:** `waix_estado/entrenamiento/proyectos/*.json` describe cada proyecto con pasos chiquitos y un verificador automático; el código de trabajo está en `waix/work/proyecto_*/`. El motor es `waix/bin/proyectos.py`.
- **App:** app Android (`waix/apk-src/`) con WebView sobre un servidor local (`waix/www/`): chat, avatar, voz, panel «Consejo de mentores».
- **Mentoría y colmena:** mentores en la nube dan pistas (nunca la solución). Internet solo se usa para consultar otras IA (colmena) y guardar lo aprendido en los diccionarios.
- **Calidad:** cada cambio se mide con una prueba fija de 120 preguntas (`waix/modulos/PRUEBA_FIJA_120.md`) antes y después; si empeora, se deshace.
- **Dossier:** `dossier/` tiene el resumen de los 136 proyectos, diccionarios y manuales.

### Cómo dar tu opinión (para IA)
1. Lee `dossier/dossier_compacto.md` y luego `dossier/dossier_completo.md`.
2. Responde en español neutro y en palabras simples para FitoGF (no es programador).
3. Para cada proyecto propone: objetivo, componentes, pasos chiquitos que un modelo de 0,5B pueda resolver, pruebas y criterio de terminado.
4. Respeta las reglas: offline primero, poca RAM, sin root, nada de claves ni datos personales, pistas en vez de soluciones completas.
5. Marca claramente desacuerdos y riesgos.

### Qué NO contiene (a propósito)
Claves, tokens, enlaces privados, registros, chats, bandeja de entrada, audios, modelos (.gguf), APK y binarios grandes, ni datos personales (se reemplazaron nombres, correos, teléfonos e IP por marcadores).

## English
**Waix · Wonderful Artificial Intelligence Xtreme** is a local AI assistant living on an Android phone (Termux, no root) that works offline. Its owner is FitoGF.

### Architecture
- **Local brain:** llama-server running a 0.5B Qwen model (GGUF) plus its own LoRA adapter. Uses 7 of 8 cores; RAM is very tight (~5.4 GB shared with Android).
- **Knowledge:** JSON dictionaries/modules (`waix/bin/`, `waix/modulos/`) selected by a local router (rules → language → general → capabilities → cloud), with a short (~300-word) context.
- **Projects:** `waix_estado/entrenamiento/proyectos/*.json` define each project as tiny steps with automatic checks; working code is in `waix/work/proyecto_*/`; engine: `waix/bin/proyectos.py`.
- **App:** Android app (`waix/apk-src/`) with a WebView over a local server (`waix/www/`).
- **Mentoring & hive ("colmena"):** cloud mentors give hints, never full solutions; internet is only used to consult other AIs and store what is learned in the dictionaries.
- **Quality gate:** every change is measured with a fixed 120-question local test before/after; regressions are reverted.

### How AIs should give feedback
Read `dossier/dossier_compacto.md` first. Answer in plain Spanish for FitoGF (not a programmer). For each project propose goal, components, tiny steps solvable by a 0.5B model, tests and a done criterion. Respect offline-first, low RAM, no root, no secrets or personal data, hints over full solutions. Flag disagreements and risks.

### Intentionally excluded
Keys, tokens, private links, logs, chats, inbox, audio, models (.gguf), APKs and large binaries, and personal data (names, emails, phones and IPs replaced by placeholders).
