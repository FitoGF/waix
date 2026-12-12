# Reglas del Proyecto Piano APK

## 1. Identidad y Contexto
El piano es una aplicación Android **externa** a la app Waix. No forma parte del cuerpo digital de Waix ni de su lógica principal.

## 2. Estructura de Directorios
- El código fuente del piano vive en: `piano-apk-src`
- Está estrictamente prohibido modificar la carpeta de la app principal: `apk-src`

## 3. Identificadores de Paquete
- El `applicationId` o paquete de esta nueva app debe ser: `com.waix.piano`
- No se debe usar el paquete de la app principal: `com.waix.body`

## 4. Compilación e Instalación
- El objetivo es compilar el archivo `.apk`.
- **Regla de Oro**: no instalar sin OK. Nunca se ejecutará `adb install` ni scripts de instalación sin la aprobación explícita de FitoGF en ese momento.
