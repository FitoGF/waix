"""Usar titiritero (25/11): ver un texto como bytes (decimal, hex, binario) y la memoria del teléfono. Solo lectura."""
import sys, json
from bits_bytes import texto_a_bytes, a_hex, a_bin, bytes_a_texto
from leer_cuerpo import resumen_memoria
ent = (sys.argv[1] if len(sys.argv) > 1 else "Hola").strip()[:40] or "Hola"
bs = texto_a_bytes(ent)
filas = [f"{ch!r:>6}  {b:>3}  0x{a_hex(b):>2}  {a_bin(b)}" for ch, b in zip(bytes_a_texto(bs), bs)] if len(bs) == len(ent) else [f"{b:>3}  0x{a_hex(b):>2}  {a_bin(b)}" for b in bs]
m = resumen_memoria()
t = f"«{ent}» en bytes ({len(bs)}):\n" + "\n".join(filas)
t += f"\n\nMemoria del teléfono: {m['MemAvailable']//1024} MB libres de {m['MemTotal']//1024} MB"
print(json.dumps({"texto": t}, ensure_ascii=False))
