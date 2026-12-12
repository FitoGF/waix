import parche

def aplicar_espera():
    viejo = "        time.sleep(1)"
    nuevo = """        try:
            import json, os
            with open(os.path.expanduser("~/waix/work/ahorro.json")) as f:
                if json.load(f).get("ahorro", {}).get("activo", False):
                    time.sleep(30)
                else:
                    time.sleep(1)
        except Exception:
            time.sleep(1)"""
    try:
        parche.reemplazar_bloque("telegram_practica.py", viejo, nuevo)
        return True
    except Exception as e:
        print(f"Error al aplicar espera: {e}")
        return False

if __name__ == "__main__":
    aplicar_espera()
