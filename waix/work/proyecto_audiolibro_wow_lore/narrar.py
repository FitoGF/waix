import re
import sys
import subprocess
import os
import tempfile

def limpiar(md: str) -> str:
    """Quita marcas de markdown básicas para dejar texto limpio de lectura."""
    # Elimina encabezados (# ## ### al inicio de línea)
    md = re.sub(r'^#{1,6}\s*', '', md, flags=re.MULTILINE)
    # Elimina asteriscos de énfasis (*texto* o **texto**)
    md = re.sub(r'\*{1,2}([^*]+)\*{1,2}', r'\1', md)
    # Elimina asteriscos sueltos que queden
    md = md.replace('*', '')
    # Normaliza espacios múltiples
    md = re.sub(r'[ \t]+', ' ', md)
    # Elimina líneas vacías excesivas
    md = re.sub(r'\n{3,}', '\n\n', md)
    return md.strip()

if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(1)
    
    entrada_md = sys.argv[1]
    salida_wav = sys.argv[2]
    
    with open(entrada_md, 'r', encoding='utf-8') as f:
        contenido = f.read()
    
    texto_limpio = limpiar(contenido)
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as tmp:
        tmp.write(texto_limpio)
        tmp_path = tmp.name
    
    try:
        subprocess.run(['espeak-ng', '-v', 'es', '-s', '150', '-w', salida_wav, '-f', tmp_path], check=True)
    finally:
        os.unlink(tmp_path)
    
    if os.path.exists(salida_wav) and os.path.getsize(salida_wav) > 1000:
        print('OK')
