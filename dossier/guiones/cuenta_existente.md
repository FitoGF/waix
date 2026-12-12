# cuenta_existente — Cuentas que ya existen
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir sincronización de contraseñas entre dispositivos (cifrado AES-GCM con clave derivada de PIN usuario) y exportar/importar bóveda.
- Componentes: `cuentas.py`, `waix-api.py` (copia), `index.html` (Gestión Cuentas), `crypto.py` (nuevo, `cryptography` no disponible → implementar AES-GCM con `pycryptodome` si está, sino `cryptography` minimal vendored).
- Pasos para el modelo local de 0,5B:
  1. Crear `crypto.py`: `derivar_clave(pin, salt) -> bytes` (PBKDF2 100k iter, SHA256, 32 bytes); `cifrar(clave, datos) -> (nonce, ct, tag)`; `descifrar(clave, nonce, ct, tag) -> datos`; usa `Crypto.Cipher.AES` (pycryptodome) o fallback `cryptography.hazmat`.
  2. En `cuentas.py`: `exportar_boveda(pin, ruta) -> bool` cifra todo el vault JSON y guarda; `importar_boveda(pin, ruta) -> bool` descifra y reemplaza.
  3. En `waix-api.py`: `POST /api/cuentas/exportar` (pin) → file download; `POST /api/cuentas/importar` (pin, file) → replace.
  4. En `index.html`: botones "Exportar bóveda" (pide PIN, descarga `.waixvault`), "Importar bóveda" (file + PIN).
  5. Añadir `rotar_salt()` en `cuentas.py`: genera nuevo salt, recifra todo; llamado tras 5 imports fallidos.
- Pruebas:
  - `derivar_clave('1234', salt)` determinista.
  - `cifrar` + `descifrar` roundtrip → datos originales.
  - `exportar_boveda` → archivo `.waixvault` (header: salt+nonce+tag+ct).
  - `importar_boveda` con PIN correcto → vault restaurado; PIN incorrecto → False.
  - `rotar_salt` cambia salt, vault sigue abriendo.
- Criterio de terminado: FitoGF en app "Cuentas" exporta/importa bóveda con PIN; funciona offline; aviso si `pycryptodome` no instalado (usa fallback puro Python lento pero funcional).
- Riesgos y cómo evitarlos: `pycryptodome` 2 MB → opcional; fallback `cryptography` vendored (solo AES-GCM) ~50 KB; PIN nunca sale del dispositivo; salt único por exportación.

