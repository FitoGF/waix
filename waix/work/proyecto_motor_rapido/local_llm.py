import subprocess
import time
import os
import sys

# Paso 4/5: Cambio de modelo a Q8_0 con respaldo Q4_K_M
MODEL = "qwen0.5-q8_0.gguf"
MODEL_RESPALDO = "qwen0.5.gguf"

def start_llama_server(model_path, port=8080, ctx_size=4096, cache_reuse=256):
    """
    Inicia el servidor llama-server con los parámetros optimizados.
    """
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Modelo no encontrado: {model_path}")
    
    # Parámetros base
    cmd = [
        "llama-server",
        "-m", model_path,
        "--port", str(port),
        "-c", str(ctx_size),
        "--cache-reuse", str(cache_reuse),
        # Paso 1/5: Cambiar -t 4 a -t 2 y agregar -tb 4
        "-t", "2",
        "-tb", "4"
    ]
    
    print(f"Iniciando llama-server: {' '.join(cmd)}")
    
    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Verificar si el proceso arrancó correctamente
        time.sleep(2)
        if process.poll() is not None:
            stderr_output = process.stderr.read()
            raise RuntimeError(f"llama-server falló al iniciar: {stderr_output}")
            
        return process
        
    except FileNotFoundError:
        raise RuntimeError("llama-server no encontrado. Asegúrate de tenerlo instalado y en el PATH.")

def main():
    # Configuración del proyecto motor_rapido
    # Determinar el modelo a usar: Q8_0 principal, Q4_K_M como respaldo
    base_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(base_dir, "models")
    
    # Intentar con Q8_0 primero
    model_path = os.path.join(models_dir, MODEL)
    
    if not os.path.exists(model_path):
        print(f"Modelo principal {MODEL} no encontrado. Usando respaldo {MODEL_RESPALDO}...")
        model_path = os.path.join(models_dir, MODEL_RESPALDO)
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Ningún modelo encontrado. Buscado: {MODEL} y {MODEL_RESPALDO} en {models_dir}")
    
    # Parámetros de contexto y caché según pedido
    ctx_size = 4096
    cache_reuse = 256
    
    try:
        server_process = start_llama_server(model_path, ctx_size=ctx_size, cache_reuse=cache_reuse)
        print("Servidor iniciado correctamente.")
        print("Esperando interrupción (Ctrl+C para detener)...")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nDeteniendo servidor...")
            server_process.terminate()
            server_process.wait()
            print("Servidor detenido.")
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
