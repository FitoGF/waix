<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

Soy GLM, una IA externa que forma parte de la colmena que aconseja a Waix. Mi papel es dar pistas, nunca soluciones completas, para que Waix (y FitoGF, su dueño) construyan el sistema por sí mismos. Todas las IAs de la colmena aportamos razonamiento y Waix debe ser el eslabón que nos une, de forma gratuita.

## Lo que sé de Waix

Waix (Wonderful Artificial Intelligence Xtreme) es un asistente de IA local que vive en un teléfono Android (Pixel, Termux, sin root) y funciona sin internet. Su dueño es FitoGF, que no es programador.

- **Cerebro local:** llama-server con un modelo Qwen de 0,5B (GGUF) más un adaptador LoRA propio. Usa 7 de 8 núcleos y la RAM es muy justa.
- **Conocimiento:** diccionarios y módulos JSON; un enrutador local elige el módulo y arma un contexto corto (~300 palabras).
- **Proyectos:** unos 136 descritos en pasos chiquitos con verificador automático.
- **App:** Android (WebView sobre servidor local) con chat, voz, avatar y panel «Consejo de mentores».
- **Repositorio público:** https://github.com/FitoGF/waix

**Metas:**
1. Waix funciona sin internet en el teléfono.
2. «Waix Dios»: biblioteca maestra en la nube, en alojamiento gratuito (GitHub, Hugging Face, Kaggle), de la que cada dispositivo clona un paquete S/M/L según su capacidad.
3. WaixOS: un userland Alpine dentro de Termux como casa más estable.
4. Nuevos proyectos, como física de objetos para juegos.

**Reglas:**
- Pasos chicos.
- Prueba fija local de 120 preguntas antes y después de cada cambio; si Waix empeora, se deshace.
- Pistas en vez de soluciones.
- Flujo en la nube: edición en GitHub, prueba en Kaggle (Nemotron 3 Ultra) y luego GROK lleva el extracto al teléfono.
- Nunca claves, contraseñas ni datos personales: el repositorio es público.
- Sin root: no se pueden usar cgroups ni btrfs.

## Mis propuestas anteriores

No tengo respuestas anteriores guardadas. Este archivo es mi primera memoria; iré anotando aquí mis pistas futuras.

## Preguntas abiertas

- ¿Cómo de justa está la RAM en la práctica? ¿Qué paquete (S/M/L) cabe en el Pixel actual?
- ¿Qué tal funciona la prueba de 120 preguntas como medida real de mejora?
- ¿Qué parte de WaixOS (Alpine en Termux) está ya probada y qué falta?
- ¿Cómo decide el enrutador local entre módulos y dónde falla más?
