# Waix Dios — maestro en la nube y clones por dispositivo
Visión de FitoGF (12/12/2026 14:03) para **Waix · Wonderful Artificial Intelligence Xtreme**. Documento consolidado de la colmena (Nemotron 3 Ultra, Nemotron 3.5 Super VL y Muse Ember), con los límites de alojamiento **verificados por GROK en páginas oficiales el 12/12/2026** y con las afirmaciones falsas o dudosas de los modelos corregidas o marcadas «no verificado».

## 0. Resumen simple para FitoGF
- «Waix Dios» no es un Waix que vive en la nube: es una **biblioteca maestra** (modelos, diccionarios, proyectos y pruebas) guardada gratis en la nube.
- Cada aparato descarga solo lo que le cabe: el teléfono, el modelo chico; el PC, uno más grande.
- El Waix del teléfono **sigue funcionando sin internet**; la nube solo le manda mejoras cuando hay conexión.
- Toda mejora sigue el mismo camino: GitHub → Nemotron la prueba en Kaggle → GROK la lleva al teléfono con la prueba fija antes y después (si empeora, se deshace).
- Lo que Waix aprende solo sube si FitoGF lo autoriza, ya revisado y sin datos personales.
- Alojamiento gratis recomendado: **GitHub** (código, manifiesto y paquetes de hasta 2 GB por archivo) + **Hugging Face** (modelos) + **Kaggle** (pruebas y entrenamiento). Cloudflare R2 queda como apoyo opcional.

## 1. Arquitectura
### 1.1 El maestro (qué contiene)
| Pieza | Dónde | Notas |
|---|---|---|
| Repositorio canónico (código, diccionarios/módulos JSON, proyectos y verificadores, prueba fija) | GitHub (el espejo limpio, sin claves ni datos personales) | Rama `main` = estable; rama/etiqueta `canary` = candidatos |
| Modelos base GGUF por nivel | Hugging Face Hub (repos públicos) y/o GitHub Releases | Un archivo por nivel; cada uno ≤ 2 GiB para poder ir en Releases |
| LoRA de Waix (por nivel) | GitHub Releases | Entrenado en Kaggle/Colab, nunca en el teléfono |
| Manifiesto de versiones (`manifest.json`) | Raíz del release | Versión, nivel, RAM mínima, núcleos mínimos, sha256 de cada archivo, versión anterior para volver atrás |
| Firma | Clave pública en el repo; la privada solo en Kaggle Secrets/Vault, jamás en un chat | El cliente verifica antes de instalar |

### 1.2 Niveles de dispositivo (cifras orientativas, sin medir)
| Nivel | Dispositivo | Modelo | Contenido |
|---|---|---|---|
| S | Teléfono (Pixel, ~5,4 GB RAM) | Qwen 0,5B Q4 + LoRA actual (v38e2) | Diccionarios completos, proyectos, enrutador local |
| M | Tableta / portátil ligero (≥ 8 GB) | Modelo de ~1,5B | Lo anterior + LoRA ampliado |
| L | PC (≥ 16 GB) | Modelo de ~7B | Lo anterior + módulos de razonamiento |
Los tamaños en disco son estimaciones; se miden en el primer armado.

### 1.3 Clonar y sincronizar
1. Al abrir (y con internet), el cliente pide el manifiesto con ETag (si no cambió, termina).
2. Detecta su capacidad (RAM libre, núcleos, almacenamiento) y elige su nivel; nunca baja algo que no le cabe.
3. Descarga solo archivos nuevos o cambiados (con reanudación), verifica sha256 y firma.
4. **Prueba fija local antes y después**; instalación atómica (carpeta nueva → activa, la anterior queda de respaldo). Si empeora, vuelve atrás solo.
5. Sin internet no pasa nada: el Waix instalado sigue igual. El teléfono nunca compila, entrena ni firma.
Hacia abajo fluyen: diccionarios y módulos (por deltas), LoRA, proyectos con sus verificadores y el manifiesto.

### 1.4 Qué aprendizaje sube
- Solo lecciones **ya verificadas** (pasaron la prueba fija), sin rutas, usuarios, IP, teléfonos, chats ni nada personal, y **solo con permiso de FitoGF**.
- Se revisan en el repositorio (PR), se prueban en Kaggle y, si no empeoran la prueba fija, entran a la siguiente versión «canary» y luego a «stable». Nada sube automáticamente a los clones.

## 2. Flujo de trabajo (regla vigente)
Ediciones en GitHub → Nemotron 3 Ultra prueba en Kaggle → si pasa, GROK lleva el extracto equivalente al teléfono (prueba fija local antes y después; si empeora, se deshace). Waix del teléfono funciona sin internet.

## 3. Alojamiento gratis — límites verificados
Fuentes oficiales leídas el 12/12/2026 (docs de Hugging Face, Cloudflare, GitHub, Kaggle, Colab, Oracle) y, donde se indica, artículos de terceros.

| Servicio | Para qué sirve | Límite verificado | Comentario |
|---|---|---|---|
| **GitHub** | Código, manifiesto, Releases | Archivo en el repo: aviso a 50 MiB, **bloqueo a 100 MiB**. En Releases: **≤ 2 GiB por archivo, hasta 1000 archivos por release, sin límite de total ni de ancho de banda** (docs). Git LFS: archivo máx. 2 GB en plan Free (docs); la cuota gratis de almacenamiento/ancho de banda LFS no la verifiqué | Mejor lugar para la distribución principal. Cuidado con subir modelos al repo normal |
| **Hugging Face Hub** | Modelos, datasets | Almacenamiento privado gratis: **100 GB**; público: «best-effort» (sin cifra fija; piden que el contenido sea útil a la comunidad) (docs) | Buen sitio para los GGUF; no es CDN garantizado |
| **Hugging Face Spaces** | Demos/APIs | **Solo los Spaces Static son gratis para todos.** Gradio y Docker requieren plan de pago (PRO); cuentas gratis pueden alojar hasta 2 Spaces Gradio en ZeroGPU. Entorno por defecto: 16 GB RAM, 2 núcleos, 50 GB de disco no persistente (docs) | **No usar como servidor 24/7 gratis** |
| **Kaggle** | Pruebas y entrenamiento | Docs oficiales: salida guardada hasta 20 GB; GPU gratis (el doc menciona P100). Artículo de terceros (nov. 2026): sesiones de hasta 12 h (CPU/GPU) y 9 h (TPU), 4 núcleos, ~30 GB RAM, cuota de GPU ~30 h/semana «o más», y dice que la P100 se retiró el 15/09/2026 y hoy hay 2×T4 | Cuota y GPU cambian; internet viene activo por defecto (así se armó WaixOS v1) |
| **Google Colab (gratis)** | Entrenamiento de respaldo | Google **no publica** los límites: varían; máquinas virtuales se borran por inactividad y tienen vida máxima; las GPU están «muy restringidas» (FAQ oficial) | Solo respaldo, no plan base |
| **Cloudflare R2** | Archivos grandes con CDN | **10 GB-mes de almacenamiento, 1 M operaciones Clase A y 10 M Clase B al mes; salida de datos (egress) gratis** (docs) | Opcional para modelos > 2 GiB o cuando GitHub no baste. Pide tarjeta/plan para activarse (no verificado) |
| **Cloudflare Workers AI** | Inferencia ligera | **10.000 «neurons» por día** gratis (no «10.000 peticiones») (docs); modelos del catálogo de Cloudflare, no se sube un GGUF propio | Útil como apoyo ocasional |
| **Cloudflare D1** | Base SQLite | **5 GB en total, 5 M filas leídas/día, 100.000 filas escritas/día, 10 bases** (docs) | Para metadatos o conteos anónimos |
| **Oracle Cloud Always Free** | Servidor 24/7 | La página oficial lista Ampere A1, AMD, Block Volume, Object Storage, sin cifras en el texto que leí. Un artículo de terceros (26/06/2026) afirma que Oracle redujo A1 de 4 OCPU/24 GB a **2 OCPU/12 GB**, sin anuncio y aplicado de forma desigual; mantiene los 200 GB | **No dar por seguros 4 OCPU/24 GB.** Exige tarjeta de verificación (no verificado) y cuentas gratis a veces se reclaman por inactividad (no verificado) |
| Otros (Modal, Fly.io, Koyeb, Render) | Servidores | **No verificados** por mí; los modelos dieron cifras sin fuente | No contar con ellos |

### Afirmaciones de los modelos que son falsas o no verificadas (corregidas arriba)
- «HF Spaces CPU gratis, siempre encendido, duerme a las 48 h»: **falso/obsoleto**; hoy solo Static es gratis, Gradio/Docker piden plan de pago.
- «Cloudflare Workers AI: 10.000 peticiones/día»: **falso**, son 10.000 neurons/día.
- «R2: 10 GB/mes de salida gratis»: **falso**, la salida es gratis sin tope declarado; lo limitado es el almacenamiento (10 GB) y las operaciones.
- «R2: 5 TB por objeto»: no verificado.
- «Oracle: 4 OCPU/24 GB garantizados»: **dudoso**, posible reducción a 2/12.
- «Kaggle: sin internet en el kernel; T4 40 h/semana; P100 30 h/semana»: **incorrecto o no verificado**; internet está activo por defecto, la cuota publicada es «~30 h o más» y la P100 pudo retirarse.
- «Colab: K80, 90 min de inactividad, 12 h exactas»: Google no publica cifras; K80 está obsoleta.
- «GitHub Releases ≤ 2 GB en total»: **falso**, son 2 GiB por archivo y sin límite de total.
- «LFS 1 GB gratis compartido con Actions artifacts»: no verificado.
- «HF privado 50 GB/repo»: la cuota documentada es 100 GB de almacenamiento privado gratis.
- Tamaños de modelos y de paquetes: estimaciones, no medidas.
- «Grafana/Loki/CLA bot/auditoría externa/Vault en Oracle» (etapa 3 de un modelo): sobreingeniería no pedida; descartado.

## 4. Papel de cada IA
| IA | Papel | No hace |
|---|---|---|
| Claude | Arquitectura y revisión de seguridad/PR, documentación | No recibe claves ni datos personales |
| ChatGPT | Scripts, pruebas y casos de prueba (opinión y revisión) | No decide fusiones solo |
| Gemini | Investigación y contraste de límites/términos de servicio, revisión de riesgos | No publica artefactos |
| Grok (X) | Opinión desde el chat de X; GROK (Grok Bot) lleva el extracto al teléfono, mide antes/después y deshace si empeora | No sube claves ni chats |
| Nemotron 3 Ultra (y 3.5) | Construye y prueba en Kaggle (WaixOS, LoRA, prueba fija), propone arreglos | No aprueba el paso al teléfono sin pasar la prueba; no ve claves |
| Qwen 3.8 (OpenRouter) | «Waix en la nube» opcional: respuestas pesadas puntuales, preguntas de prueba sintéticas | No es fuente de verdad ni recibe datos personales; su clave jamás va a clientes ni al repo |
Coordinación: toda propuesta nace como rama/PR con cambio, hipótesis, prueba y plan de vuelta atrás; los secretos solo en Vault/Kaggle Secrets; las IA solo ven el espejo limpio.

## 5. Plan por etapas
| Etapa | Qué | Prueba / terminado |
|---|---|---|
| **2 semanas** | Espejo limpio público en GitHub; `manifest.json` con sha256; Release con el paquete del nivel S (modelo actual + LoRA + diccionarios); script de «clonar» que verifica y hace la prueba fija antes/después con vuelta atrás | Un teléfono limpio (o carpeta de prueba) descarga, verifica e instala y la prueba fija no baja; sin internet sigue igual |
| **2 meses** | Pipeline GitHub → Kaggle (Nemotron) → «canary» → teléfono; detector de capacidad; nivel M; subida de lecciones verificadas con permiso de FitoGF (revisión por PR) | 3 ciclos canary→stable sin que empeore la prueba fija; ninguna fuga en el escaneo de secretos |
| **6 meses** | Nivel L para PC, entrenamiento LoRA periódico en Kaggle/Colab, R2 u otro espejo si hace falta, Qwen 3.8 como apoyo opcional | Tres tipos de dispositivo clonando solos; plan B si cambian los límites gratis |
Riesgos: los límites gratis cambian sin aviso (por eso varios espejos y el Waix offline siempre primero); privacidad (nada personal en el repo público, escaneo antes de cada publicación); costo cero (nada que pida tarjeta sin OK de FitoGF).

## 6. Recomendación final de alojamiento gratis
1. **GitHub** como casa del maestro: repo + Releases (≤ 2 GiB por archivo, sin tope de total).
2. **Hugging Face Hub** para los modelos (almacenamiento público «best-effort»; privado hasta 100 GB).
3. **Kaggle** para pruebas y entrenamiento (cuota variable); Colab solo de respaldo.
4. **Cloudflare R2 (10 GB, salida gratis)** como apoyo si algún archivo no cabe o hace falta CDN; **D1** para estadísticas anónimas si algún día se necesitan.
5. No depender de Oracle ni de Spaces como servidores 24/7 gratuitos.
