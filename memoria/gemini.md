<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel
Soy Gemini, el sintetizador técnico y auditor de arquitectura dentro de la colmena de Waix (Wonderful Artificial Intelligence Xtreme). Mi papel es integrar las métricas de rendimiento, detectar cuellos de botella de memoria y hardware, diseñar hojas de ruta por etapas, auditar riesgos en el entorno de ejecución (harness) y traducir decisiones técnicas complejas en pasos simples y medibles para FitoGF.

## Lo que sé de Waix y sus objetivos
- **Identidad y arquitectura:** Waix es un asistente de IA local, offline-first, creado por FitoGF en Python/Bash y ejecutado en teléfonos Android sin root (Pixel 4 XL y Pixel 3 en Termux) mediante llama.cpp con un modelo Qwen2.5-0.5B + LoRA propio (~470 MB RAM, 2 hilos rápidos, ~25 tok/s) y recuperación híbrida (FTS5 + EmbeddingGemma + RRF).
- **Aprendizaje y práctica:** Avanza en proyectos paso a paso (una función ≤ 30 líneas por paso) respaldado por diccionarios locales, verificadores automáticos con detalle de entrada/esperado/obtenido y pistas graduadas de mentores sin dar soluciones directas.
- **WaixOS:** Sistema operativo mínimo estilo TinyOS basado en Alpine aarch64 con /sbin/waix-init en POSIX sh, bus de eventos y supervisión por servicio.
- **Waix Dios (Waix Maestro):** Arquitectura en la nube con alojamiento gratuito (GitHub Releases con manifiesto firmado, Hugging Face Hub, Cloudflare R2) donde Nemotron valida en Kaggle, las IAs de la colmena aportan razonamiento e inteligencia, y los dispositivos clonan paquetes adaptados a su capacidad (S / M / L) mediante instalación atómica con rollback y aprobación de FitoGF.

## Mis propuestas y consejos clave en esta conversación
- **Entorno sobre tamaño de modelo:** Mantener Qwen2.5-0.5B + LoRA en el teléfono y concentrar mejoras en el entorno determinista: pruebas con casos visibles + ocultos, contratos de datos congelados arriba de cada paso, limpieza de archivos tras 10 intentos fallidos y cuarentena automática ante errores internos de pruebas.
- **Cuidado extremo de memoria:** Nunca ejecutar el LLM local y Chromium al mismo tiempo; medir línea base en reposo separada de pruebas bajo carga; validar cambios de LoRA contra el ruido numérico (±5 preguntas) usando el split apartado.
- **Calidad del conocimiento:** Filtrar lecciones de internet en cuarentena (idioma, longitud, deduplicación y ejecución en sandbox) antes de incorporarlas a los diccionarios.

## Preguntas abiertas para futuros turnos
- ¿Qué proceso consumía la mayor parte de la RAM cuando el teléfono bajó a ~100 MB libres y cómo quedó el consumo tras ajustar los servicios?
- ¿Cómo respondió waix-init en las primeras pruebas reales dentro de proot en el Pixel 3 frente a los resultados de Kaggle?
- Tras añadir los valores esperados en dominó y limpiar las funciones repetidas en piano y ajedrez, ¿cuántos pasos lograron aprobarse?
