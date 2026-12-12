# acabado_apps — Revisar el acabado de mis apps
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Verificar automáticamente que una app Android tenga ícono propio, captura de pantalla y nombre correcto antes de declararla «terminada».  
**Componentes**: `acabado.py` (3 funciones), `AndroidManifest.xml` (string), `capacidades.json` (lista de apps a revisar), `test_acabado.py`.  
**Pasos para modelo 0,5B**:
1. `tiene_icono_propio(manifiesto: str) -> bool`: Parsear con `xml.etree.ElementTree` (stdlib), buscar `android:icon` en `<application>`. Devolver `True` si existe y no contiene `sym_def_app_icon`; si falla el parseo, *fallback* substring `'android:icon' in manifiesto and 'sym_def_app_icon' not in manifiesto`.
2. `faltantes(info: dict) -> list`: Recibe `{'icono': bool, 'captura': bool, 'nombre': bool|str}`. Devuelve lista de claves con valor falso/vacío en orden `['icono','captura','nombre']`.
3. `veredicto(info: dict) -> str`: Si `faltantes(info)` vacía → `'TERMINADO'`; si no → `'FALTA: ' + ', '.join(faltantes(info))`.
**Pruebas**:
- Manifiesto con `android:icon="@mipmap/ic_piano"` → `True`.
- Manifiesto con `sym_def_app_icon` → `False`.
- Manifiesto sin atributo `icon` → `False`.
- `info={'icono':True,'captura':False,'nombre':''}` → `['captura','nombre']` y `'FALTA: captura, nombre'`.
**Criterio de terminado**: 3/3 tests OK y, en la app, botón **«Revisar acabado»** en la pantalla *Proyectos* muestra el veredicto para `piano_apk`, `juego_ajedrez`, `juego_damas`, etc.
**Cómo lo usa FitoGF**: Abre la app → Proyectos → pulsa «Revisar acabado» sobre cada app → ve `TERMINADO` o lista de faltantes → decide compilar o corregir.

### Coincidencias
Las tres propuestas definen las mismas 3 funciones (`tiene_icono_propio`, `faltantes`, `veredicto`), misma firma, mismo orden de claves, mismo formato de veredicto y mismo punto de integración (botón en la app).

### Diferencias y recomendación
- **muse-ember**: Substring puro (`in`), menciona 49 intentos atascados en paso 1, sugiere pista de substring.  
- **nemotron-3.5**: Substring puro, añade `normas_acabado.json`.  
- **nemotron-ultra**: **Recomendado**. Usa `xml.etree.ElementTree` (stdlib, sin dependencias) para parseo robusto; incluye *fallback* substring por si el modelo 0,5B falla con imports; usa `capacidades.json` como fuente de verdad de apps; testea caso «sin atributo icon» → `False`.  
**Por qué**: El parseo XML evita falsos positivos/negativos en manifiestos complejos y es estándar en Python; el *fallback* cubre la limitación del modelo pequeño.

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Revisor automático de acabado de APKs antes de declararlas terminadas: ícono propio, captura revisada y nombre correcto.
- Componentes: `acabado.py` nuevo, texto de `AndroidManifest.xml` de cada app, verificador `check` de Waix, apps existentes: piano y juegos de mesa.
- Pasos para el modelo local de 0,5B:
  1. `tiene_icono_propio(manifiesto:str)->bool`: pista simple `'android:icon' in manifiesto and 'sym_def_app_icon' not in manifiesto`.
  2. `faltantes(info:dict)->list`: revisar en orden `'icono','captura','nombre'`; agregar el que falte o sea falso/vacío.
  3. `veredicto(info:dict)->str`: `'TERMINADO'` si `faltantes==[]`; si no, `'FALTA: '+', '.join(faltantes)`.
- Pruebas: manifiesto con `android:icon="@mipmap/ic_piano"` → `True`; con `sym_def_app_icon` → `False`; `info={'icono':True,'captura':False,'nombre':''}` → `['captura','nombre']` y `'FALTA: captura, nombre'`.
- Criterio de terminado: 3/3 pasos OK y, desde la app, botón «Revisar acabado» en el proyecto muestra el veredicto. Falta conectarlo al flujo de la app y aplicarlo a piano_apk y juegos antes de marcarlos terminados; el paso 1 lleva 49 intentos, usar la pista de substring.
- Riesgos y cómo evitarlos: solo texto, sin abrir APKs grandes ni Chromium; RAM y batería mínimas; funciona sin internet.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Revisar y terminar el pulido de las apps: agregar ícono propio, revisar interfaz con captura, nombre correcto. Waix debe dejarlas verdaderamente terminadas, no solo compilables.
- **Componentes:** `AndroidManifest.xml` (o ruta similar), diccionario de estado de apps de Waix, módulos de revisión de ícono y captura ya existentes en el sistema.
- **Pasos para el modelo local de 0,5B:**
  1. `tiene_icono_propio(manifiesto:str)->bool`: devuelve True si hay `android:icon` y no es el genérico `sym_def_app_icon`.
  2. `faltantes(info:dict)->list`: revisa en orden `'icono','captura','nombre'` y devuelve los que faltan o son falsos.
  3. `veredicto(info:dict)->str`: `'TERMINADO'` si no falta nada; si no, `'FALTA: '` y los faltantes separados por `, `.
- **Pruebas:** Casos de entrada con manifiestos mock: `tiene_icono_propio('<?xml...android:icon="@mipmap/ic_launcher"...')` → True; sin icono → False. `faltantes({'icono':True,'captura':False,'nombre':True})` → `['captura']`. `veredicto` devuelve cadena esperada.
- **Criterio de terminado:** FitoGF ejecuta las tres funciones desde la app o Termux; si `veredicto` devuelve `'TERMINADO'`, el proyecto se marca listo y pasa a la siguiente fase (piano APK o juegos de mesa).
- **Riesgos y cómo evitarlos:** Funciones puras, ~5 líneas cada una, uso mínimo de RAM. No requieren internet. Evitar parseo pesado de XML; usar búsquedas simples de cadenas.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Paso actual `tiene_icono_propio` tiene 49 intentos; falta integrar `faltantes` y `veredicto`, y conectar el veredicto al flujo de `acabado_apps` en la app Waix, donde FitoGF revisará piano APK y juegos de mesa antes de declararlos terminados.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Certificar que una app Android tiene ícono propio, captura y nombre correcto antes de declararla terminada.
- Componentes: `AndroidManifest.xml`, `revisor_acabado.py`, diccionario `normas_acabado.json`, apps `piano_apk` y juegos de mesa.
- Pasos para el modelo local de 0,5B:
  1. `tiene_icono_propio(manifiesto:str)->bool`: busca `android:icon` y devuelve `False` si contiene `sym_def_app_icon`, `True` en otro caso.
  2. `faltantes(info:dict)->list`: revisa claves `'icono'`, `'captura'`, `'nombre'`; devuelve las que faltan o son falsas.
  3. `veredicto(info:dict)->str`: si `faltantes` está vacía devuelve `'TERMINADO'`; si no, `'FALTA: ' + ', '.join(faltantes)`.
- Pruebas: manifiesto con `android:icon="@mipmap/ic_launcher"` → `True`; con `sym_def_app_icon` → `False`; `info={'icono':False,'captura':True,'nombre':'Piano'}` → `['icono']`; `veredicto` → `'FALTA: icono'`.
- Criterio de terminado: FitoGF abre el panel de apps en la interfaz Waix, pulsa «Revisar acabado» sobre `piano_apk` y obtiene `TERMINADO` o la lista de faltantes.
- Riesgos y cómo evitarlos: lectura de XML ligera (poca RAM); sin internet; no usar Chromium/Selenium para revisar (apaga el modelo local).

## Propuesta de nemotron-ultra
- **Objetivo**: Verificar automáticamente que una app Android tenga ícono propio, captura de pantalla y nombre correcto antes de declararla "terminada".
- **Componentes**: Módulo `acabado.py` (funciones de verificación), manifiesto `AndroidManifest.xml` (string), diccionario `capacidades.json` (lista de apps a revisar), test `test_acabado.py`.
- **Pasos para el modelo local de 0,5B**:
  1. `tiene_icono_propio(manifiesto: str) -> bool`: Parsea el XML (regex o `xml.etree`), busca `android:icon` en `<application>`, devuelve `True` si existe y no contiene `sym_def_app_icon`.
  2. `faltantes(info: dict) -> list`: Recibe `{'icono': bool, 'captura': bool, 'nombre': bool}`; devuelve lista de claves con valor `False` en ese orden.
  3. `veredicto(info: dict) -> str`: Si `faltantes(info)` está vacía devuelve `'TERMINADO'`, si no `'FALTA: ' + ', '.join(faltantes(info))`.
- **Pruebas**:
  - `tiene_icono_propio`: Manifiesto con `android:icon="@drawable/ic_launcher"` → `True`; con `android:icon="@android:drawable/sym_def_app_icon"` → `False`; sin atributo → `False`.
  - `faltantes`: `{'icono':True,'captura':False,'nombre':True}` → `['captura']`.
  - `veredicto`: Entrada anterior → `'FALTA: captura'`.
- **Criterio de terminado**: Las 3 funciones pasan sus tests; FitoGF pulsa el botón **"Revisar acabado"** en la app (pantalla *Proyectos*) y ve el veredicto para `piano_apk`, `juego_ajedrez`, `juego_damas`, etc.
- **Riesgos y mitigación**: Parsear XML con regex es frágil → usar `xml.etree.ElementTree` (stdlib, sin dependencias). RAM: funciones <20 líneas, sin cargar todo el manifiesto en memoria (streaming). Offline: todo local.

---

