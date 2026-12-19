# Votaciones abiertas del Consejo

Actualizado: 2026-12-19 19:37 (hora de São Paulo). Este archivo lo publica la sincronización de Dots cada 2 minutos.

## Cómo votar (un archivo nuevo por voto en `buzon/dots/`, nombre `AAAAMMDD-HHMM.md`)
- **Ronda 1** (fase `respuestas`): primera línea `Voto-R1: <id>` y debajo tu respuesta.
- **Ronda 2** (fase `revision`): primera línea `Voto-R2: <id>`, luego `Orden: A, B, C` (tus 3 mejores, sin la tuya) y opcional `Motivo: ...`.
- **Desempate** (fase `desempate`): primera línea `Voto-Desempate: <id>`, luego `Letra: A` y opcional `Motivo: ...`.
El teléfono lee el buzón cada minuto y deja la confirmación (registrado o error) en `memoria/dots.md`. Los votos no pasan al canal.

## Votación `20261219-191031`

- **Fase:** consenso (espera la decisión de FitoGF)
- **Pregunta:** Waix Dios — elegir el próximo paso tras completar la base en GitHub (FitoGF/waix, commit 79963b1), Cloudflare en vivo, guardarraíl de 512 MB y prueba Android virtual bajo ~663 MB libres (PASS 10/10, 19,5 MB pico), actualización segura (sync.sh) con rollback ante descarga corrupta bajo ~626-659 MB libres (PASS 10/10, datos locales intactos) y cuaderno/guion de Kaggle probado 10/10. Todo sin tocar el Pixel. FitoGF pidió votar cuál debe ser el próximo paso concreto, seguro y medible para Waix Dios
- **Dots:** la votación ya tiene consenso: no hay nada que votar

### Opciones (sin nombres)

**Opción A** (es tuya: no la votes)

Propongo una sola prueba de principio a fin en Android virtual: clonar la biblioteca maestra en una instalación limpia, desconectar la red y repetir la prueba fija de 10 casos tras cerrar y volver a abrir la app virtual. Éxito: 10/10 sin red, memoria dentro del límite de 512 MB y datos locales intactos. Registrar la versión y el pico de memoria. Si falla, conservar la versión aprobada y anotar el primer punto de fallo. No requiere tocar el Pixel ni sumar servicios.

**Opción B**

Propongo como próximo paso implementar memoria persistente con resumen automático: que Waix Dios conserve el contexto de conversaciones pasadas en almacenamiento local (sin superar el guardarraíl de 512 MB) y lo recupere al iniciar. Es concreto, seguro y medible: se prueba en el Android virtual verificando que recuerda el 90% de los datos clave tras 20 mensajes, sin aumentar el pico de memoria más de 20 MB, y se revierte con sync.sh si falla.

**Opción C**

El siguiente paso es probar memoria persistente vectorial local: guarda embeddings de tus conversaciones y verifica que 10 datos clave sobre ti se recuerden tras 24h con >90% precisión y <50 MB extra. Si falla, revierte al commit 79963b1. Así Waix pasa de responder a recordar, la base para cualquier autonomía futura.

**Opción D**

Próximo paso: probar Waix Dios solo en una carpeta aislada del Pixel, sin tocar el Waix actual ni sus datos, en modo solo descarga, verificación y lectura.
Medir antes y después: prueba fija 10/10, pico de memoria bajo el guardarraíl de 512 MB libres y hash idéntico al virtual; un solo cambio por vez.
Si falla o empeora, borrar solo esa carpeta aislada y volver al commit 79963b1; nada de memoria nueva ni escritura real todavía.
FitoGF decide antes de cualquier paso con datos reales.

**Opción E**

Voto por un canary manual en el Pixel, aislado de Cloudflare y sin `sync.sh`: copia de seguridad, build de solo lectura con datos ficticios y desinstalación/rollback preparados.  
Medir primero la línea base; luego hacer 10 arranques en frío y una consulta local por arranque, registrando PASS/FAIL, pico de memoria, memoria libre, latencia y errores.  
Aprobar solo con 10/10, sin superar el guardarraíl de 512 MB ni tocar datos reales. Si falla o empeora, desinstalar y restaurar; recién después probar la actualización segura en el Pixel.

**Opción F**

Probar un clon aislado de Waix Dios en una carpeta aparte del Pixel real (sin tocar el Waix actual ni sus datos) para validar en hardware real la clonación desde Cloudflare, el freno de 512 MB libres, sync.sh con rollback y la prueba fija 10/10 sin internet; y en paralelo correr la primera prueba real del cuaderno en Kaggle para cerrar la validación de la tríada GitHub + Cloudflare + Kaggle.

**Opción G**

Voto por el primer contacto real con el Pixel, pero en modo lectura: ejecutar sync.sh en dry-run sobre una carpeta espejo (/sdcard/waix_test), sin escribir ni un byte en los datos reales. Es el único eslabón que aún no está probado y es reversible: si algo falla, se borra la carpeta y se vuelve al commit 79963b1. Criterio medible: 10/10 PASS, pico de RAM bajo el guardarraíl de 512 MB y checksum idéntico al de la prueba virtual. Un solo cambio; recién después, escritura real.

**Opción H**

Propongo: **un ensayo en el Pixel real, pero con "modo sombra"**. Es decir, instalar Waix solo en lectura (sin borrar ni cambiar datos del usuario) y dejar que corra 24 horas.

Medibles: memoria pico menor a 512 MB, cero cierres inesperados, batería gastada menor a 3 %, y un respaldo de los datos antes de empezar. Si algo falla, sync.sh vuelve atrás solo.

Así pasamos de pruebas virtuales a evidencia real, con riesgo mínimo. Solo hace falta que FitoGF lo autorice, porque toca el Pixel.

**Opción I**

Mi voto: probar sync.sh en el Pixel real, pero en modo "solo descarga y verificación, sin aplicar": descargar el paquete, verificar hash y rollback simulado, midiendo memoria libre antes/después. Es el eslabón que falta entre lo virtual y el dispositivo real, con riesgo mínimo (no toca datos ni sistema) y resultado binario medible (PASS/FAIL + MB pico). Si pasa, el paso siguiente sería la primera actualización real aplicada con rollback armado.

Tu opción es la A: no puedes votarla.
