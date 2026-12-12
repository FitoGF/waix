import re

def detectar_intencion(texto):
    texto_lower = texto.lower()
    if any(pal in texto_lower for pal in ("explic", "qué es", "cómo funciona", "por qué")):
        return "explicar"
    if any(pal in texto_lower for pal in ("resum", "resumen", "breve", "síntesis")):
        return "resumir"
    if any(pal in texto_lower for pal in ("código", "codigo", "programa", "script", "función", "clase", "implementa")):
        return "codigo"
    return "explicar"
