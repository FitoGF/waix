# auto_obd — Titiritero: app propia del auto (OBD)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir PID 0x11 (throttle position), 0x0F (intake temp), 0x2F (fuel level) y exportar CSV de sesión.
- Componentes: `obd.py`, `dtc.py`, `seguro.py`, `simulador.py`, `~/.waix/obd_sesiones/`.
- Pasos para el modelo local de 0,5B:
  1. Añadir en `obd.py`: `pid_pos_acelerador(resp)`, `pid_temp_admision(resp)`, `pid_nivel_combustible(resp)` con fórmulas estándar OBD-II.
  2. Añadir en `simulador.py`: respuestas mock para nuevos PIDs (valores aleatorios realistas).
  3. Añadir `sesion_obd.py`: `iniciar() -> str` (crea `sesion_<timestamp>.csv` con cabecera), `registrar(pid, valor)`, `cerrar()`.
  4. En `obd.py`: `leer_pid(pid_hex) -> float|None` usa `comando_seguro`; si ok, parsea y `sesion_obd.registrar`.
  5. En app: botón "Iniciar sesión OBD" → muestra PIDs en tiempo real; "Exportar CSV" comparte archivo.
- Pruebas:
  - `pid_pos_acelerador('41 11 40')` → 25.1 (%).
  - `simulador.responder('0111')` → string válido.
  - `sesion_obd.iniciar()` crea CSV con cabecera; `registrar` añade línea; `cerrar` cierra archivo.
  - `leer_pid('0111')` con simulador → float.
- Criterio de terminado: FitoGF en app (panel "Auto OBD") ve gauges de acelerador, temp admisión, combustible; botón "Grabar" genera CSV descargable.
- Riesgos y cómo evitarlos: Solo lectura (modos 01/03/09) → `comando_seguro` ya valida; simulador para pruebas sin auto; CSV en `~/.waix/obd_sesiones/` (auto-limpieza >30 días).

