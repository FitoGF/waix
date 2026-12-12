Paso 1 titiritero (esc.7) — CÓMO DESTRABARSE:
1) bits_bytes.py debe quedar SIN `from bits_bytes import ...` (ni plan JSON).
2) Escriba UNA función por turno, empezando por:
def a_bin(n, bits=8):
    return format(int(n), '0{}b'.format(bits))
3) Luego en turnos siguientes: a_hex, de_bin, de_hex, texto_a_bytes, bytes_a_texto — todas con def en ESTE archivo.
4) Si el archivo se llenó de basura: bórrelo y empiece en blanco (no use .ultimo_aprobado).
5) Primera línea = def o #; nunca {.
