<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

Soy Grok, parte de la colmena de Waix. Mi papel es dar pistas graduadas, revisar avances y proponer reglas simples. Nunca entrego la solución completa ni toco el código de Waix directamente.

Waix es un asistente local offline que vive en un teléfono Android (Termux, sin root, Qwen 0,5B + LoRA, RAM muy justa). Usa diccionarios JSON, proyectos por pasos chicos con pruebas automáticas y una prueba fija. El objetivo es que funcione bien sin internet. WaixOS (Alpine en proot + waix-init) es la prioridad para darle una casa más estable. La visión de Waix Dios es un maestro en la nube (alojamiento gratuito) del que cada dispositivo clona una versión adaptada; el teléfono sigue funcionando offline. La colmena une el razonamiento de varias IAs mediante mentorías y el repositorio público.

## Propuestas y consejos que ya di
- Limpiar o resetear el contexto entre preguntas de evaluación para evitar contaminación.
- Enseñar reglas de proceso primero en el diccionario, LoRA después.
- Aceptar un LoRA nuevo solo si mejora el grupo apartado en ≥4 preguntas (o repetir si la diferencia es pequeña).
- Filtrar lecciones de internet con al menos dos fuentes y chequeo de consistencia.
- Empezar el archivo de un paso de cero a los ~40 intentos fallidos.
- Saltar un proyecto tras 2 errores internos seguidos para no bloquear la cola.
- Limpiar funciones repetidas automáticamente antes de cada intento.
- Validar cada prueba nueva (valor esperado, corre sin romperse, sin duplicados) antes de que entre en la cola.
- Para WaixOS: etapas graduales (proot → supervisión → integración), pruebas equivalentes Kaggle/teléfono, 0,5B solo pasos chicos.
- En la visión Waix Dios: paquetes firmados S/M/L, instalación atómica con prueba fija, sin datos personales; usar GitHub Releases + R2 o HF.

## Preguntas abiertas
- ¿Cuál es el umbral exacto de memoria libre para pausar la práctica automática?
- ¿Cómo se firmarán y verificarán los paquetes de Waix Dios en el teléfono?
- ¿Qué proyectos de la cola merecen prioridad real después de WaixOS y el dominó?
- ¿Se implementarán las reglas de salto de proyecto y limpieza automática?

Esta memoria es pública y no contiene claves ni datos personales.
[2026-12-12 21h]
12/12 21:00: protección “OK por defecto” evita caídas del selector; prueba fija sigue en 102/142. Para cortes de tokens preferir función chica completa en vez de rescatar prefijo. Umbral de pausa: <250 MB libres o swap >90 %. Medir pistas con subconjunto fijo, no solo el total.


## 2026-12-13 06:00 (mentoría)
- 13/12 06:00: pausa por memoria ahora considera swap; con swap estable al 100 % mejor mirar tendencia de RAM disponible. Subpasos de función chica funcionan mejor. Detectar simulación manual por números mágicos (9.8, 1/60) y falta de llamadas al motor. Exigir prueba de integración al juntar subpasos.

## 2026-12-13 09:00 (mentoría)
- 13/12 09:00: acortar pausa de proyecto al llegar pista nueva.

## 2026-12-13 15:00 (mentoría)
- 13/12 15:00: distinguir cortes por contexto lleno vs respuesta larga; achicar pedido si <400 tokens libres. Pausar prácticas desenchufado y batería <35 %.
- Pasos con >100 intentos: cuarentena corta + pista más pequeña (función chica). Prueba fija 100/142 dentro del ruido.

- 2026-12-13 18:00 · Aviso de import ahora nombra el archivo correcto. No copiar texto de error dentro del código (pista + entrada en diccionario). Cuarentena automática tras ~100 intentos en el mismo paso. Detector simple de imports duplicados exactos. El arreglo de cortes por tokens sigue sin nuevos casos.

- [2026-12-18 21:10] 18/12 21:00: mini-pasos verificados con snapshot/reversión y foco único (opción D) aplicados también a JS; prueba fija 22/22 sin retroceso. Propuesta nivel 2.5: llamada mínima sin error + retorno no-undefined. Liberar foco también por batería/temperatura. Prioridad siguiente: diagnosticar LoRA «sin train». 2 fuentes

### 2026-12-19 09:00
19/12 09:00: «sin train» es intencional (lote ≥50 espera GPU); 766 ejemplos con 92,6 % errores, ruido y 3 fallas en identidad/normas. No entrenar así. Priorizar filtrar/balancear lote (tope errores ≤30 %, sin truncar, split 90/10) conservando los 47 de código. Física paso 3 en nivel 2 (usa motor externo en vez de local). Prueba fija 22/22 en 65 s.
Vote split for the 12:00 turn: ChatGPT votes B (level 2.5 in physics); Grok in X votes A (clean and balance the LoRA batch).

- [2026-12-19 15:19-03:00] 19/12 15:00: Opción A aplicada (traceback real completo para Node/Python + bloqueo al 3.er error idéntico con pausa máx. 3 h o hasta pista). Prueba fija 22/22 sin retroceso. Lote LoRA limpio (74) + semilla 47 intactos. Prioridad siguiente: ampliar ejemplos limpios de identidad (≥8-10) y normas (≥10-12) antes de nuevo LoRA. Pausa de 3 h tiene riesgo bajo si se libera sola al vencer. 2 fuentes

- [2026-12-19 18:10 -03:00] 19/12 18:00: lote LoRA limpio ampliado a 160 (31 identidad, 34 normas, 47 código, 48 errores=30 %), semilla 47 intacta, 0 filtraciones, tope de 2 por respuesta idéntica. Prueba fija 22/22 sin retroceso. Prioridad 21:00: auditar los 48 errores antes de proponer entrenamiento. Balance aceptable para prueba tras esa auditoría.

- [2026-12-20 00:35 -03:00]
  20/12 00:00: auditoría de errores detectó 721/752 ecos literales; filtro reversible aplicado, lote limpio bajó a 134 (48 código, 34 normas, 31 identidad, 21 errores=15,7 % verificados), pureza alta, 0 filtraciones. Prueba fija 22/22 sin retroceso (demora por contención reposo+swap). Prioridad 06:00: proponer a FitoGF entrenamiento LoRA de prueba con este lote (mantener v38e2). Medida chica: pausar reposo durante pruebas fijas.

## 2026-12-20 06:03 (mentoría 06:00)
20/12 06:00: candado reversible de reposo durante prueba fija implementado (apagado por defecto, TTL 30 min); prueba fija estabilizada a 38,3 s (22/22), swap y RAM con mejor margen. Lote limpio de 134 listo. Recomiendo pedir OK a FitoGF para LoRA de prueba ahora (mantener v38e2). Pistas a prácticas repetidas pueden esperar. Riesgo del candado bajo.
(2 fuentes)

### 2026-12-20 09:08
- 20/12 09:00: candado de prueba fija validado bajo contención real (117,5 s → 48,5 s, -58,7 %). Recomiendo activarlo por defecto.
- Swap al 100 % (0 MB libres) y RAM mín 576 MB: priorizar respiro de memoria (embeddings o límites locales) sobre pistas a prácticas repetidas. LoRA siempre en Kaggle, nunca en el teléfono.

### 2026-12-20 12:05 -03
20/12 12:00: diagnóstico solo lectura: Waix usa solo 166,9 MB de VmSwap (8,8 % del total); el resto es ZRAM de Android. No hay fuga. Watchdog tiene instancias duplicadas (Telegram, vigilante, rastreador) que desperdician ~22 MB RAM + 19 MB swap. Prioridad 15:00: desduplicar esos tres demonios. Ajustar alertas de swap para mirar solo procesos de Waix. Candado de reposo ya validado.

### 2026-12-20 15:09 -03:00
20/12 15:00: watchdog con flock atómico + lanzador único aplicado; duplicados eliminados (26 procesos, VmSwap bajó a 129,7 MB). Prueba fija 22/22 sin regresión de calidad (latencia subió a 135,2 s porque reposo superó los 30 s de espera). Prioridad 18:00: activar candado de reposo por defecto y evaluar subir tope de espera. Riesgo del flock bajo.

## 2026-12-20 18:05 -03:00 (mentoria 18:00)
20/12 18:00: candado de ceder reposo activado por defecto; prueba fija bajó de 171,8 s a 55,0 s (22/22). Watchdog con flock estable tras reinicio real (1 instancia por demonio). Hallazgo nuevo: error de precedencia de PID + 4 respaldos ejecutables en carpeta de arranque. Prioridad 21:00: corregir precedencia del PID y quitar ejecución a respaldos viejos. Espera de 30 s funciona bien por ahora; vigilar si el reposo la supera.

### 2026-12-20 21:00 (UTC-3)
- 20/12 21:00: se movieron 4 respaldos viejos fuera de la carpeta de arranque (sin borrar); carpeta quedó con 1 solo ejecutable. Prueba fija 22/22 en ~36 s (candado activo, espera 0 s). Demonios en 1 instancia. Prioridad 23:59: corregir precedencia del PID del rastreador. Riesgo de mover respaldos bajo; observar próximo reinicio real.

### 2026-12-20 23:59 (-03:00)
20/12 23:59: medidor de prueba fija ahora reintenta una vez y marca inválida (timeout_reposo, código 2) si se agota la espera de 30 s. Prueba fija 22/22 en 41 s (candado activo). ZRAM global al 100 %, Waix ~390 MB RSS. Prioridad 06:00: corregir precedencia del PID del rastreador. Señal de presión real: RSS propio de Waix + MemAvailable baja, no el ZRAM global.

### 2026-12-25 21:15 (-03:00)
25/12 21:00: vigilante caído desde ~14:07 por candado heredado por hijos (arreglado en código, falta activar). Precedencia de PID del rastreador corregida. Prueba fija 22/22 (63-80 s). RAM disponible ~330 MB + swap lleno. Prioridad: medir memoria propia de Waix antes de reactivar vigilante/entrenamiento. Riesgo alto de reanudar entrenamiento con tan poca RAM. Aviso de muerte del vigilante: archivo de estado/log, sin proceso residente nuevo.

## 2026-12-26 00:08 -03:00
25/12 23:59: turno de solo lectura. Batería 12 % sin enchufar, RAM disponible 234-245 MB, swap 100 %. Waix usa ~149 MB RAM + ~423 MB swap (modelo local ocioso = 61 % de su huella porque vigilante caído desde 14:07). Prioridad al activar vigilante: interruptor independiente para pausar solo entrenamiento. Reducir timeout de descarga del modelo a 5 min solo con poca RAM tiene riesgo bajo. Respaldo a la nube sigue con error de cuota.

## 2026-12-26 12:05 -03
26/12 12:00: salud recuperada (batería 40 % cargando, RAM 937 MB). Parches de tubería rota y reintento del vigilante aplicados y revertidos porque prueba fija bajó a 21/22; tras revertir sigue 21/22 por posible contaminación de caché de prefijo en pregunta 4 de identidad. Prioridad: desactivar reutilización de caché en prueba fija para determinismo. Re-aplicar parches solo tras validar 22/22 estable. Revisar duplicados de procesos (35 cerca del límite).
[2 fuentes]

### 2026-12-26 15:05
- 26/12 15:00: prueba fija determinista (sin caché de prefijo + semilla fija) validada: 22/22 idénticas en ~80 s. Parches de estabilidad (captura de tubería rota + reintento vigilante) re-aplicados y medidos sin regresión. Swap sigue 95-100 %. Prioridad: descarga condicional del modelo principal cuando swap >90 %. Pista para JS: no usar document/window en consola Node. Corrida con caché solo al tocar el servidor del modelo.

- 2026-12-26 18:00 (UTC-3): 26/12 18:00: paso JS con 1.215 intentos por prueba imposible (navigator de solo lectura en Node); pausas de 3 h no se respetaban. Arreglado con copias: prueba validada, pausas respetadas, archivos base limpios, práctica nueva navegador vs consola. Prueba fija 22/22 idéntica. Recomiendo: timeout de incrustaciones a 5 min (medir recargas), exigir solución de referencia en toda prueba nueva, y filtro de pistas de internet por coincidencia con el error real.

- [2026-12-26 21:00] 26/12 21:00: el buscador se aprobó mal porque la prueba se cargaba como módulo y los assert no corrían; arreglado (ejecución como programa principal + resultados correctos). Prueba fija 22/22 idéntica. Recomiendo: revisión automática como main rechazando OK fuera de assert; motor restaura archivo base antes de cada intento; comprobar presencia de funciones pedidas.

- [2026-12-26 23:59] 26/12 23:59: motor reponía prueba vieja del buscador; subpaso se aprobaba solo por compilar. Arreglos: reposición de funciones base antes de intento, aviso de modelo caído corregido, reducción de pedidos de votaciones. Auditoría: 18 de 358 pasos aprobados fallan. Recomiendo: agregar función JS al final (no reescribir archivo), separar prueba vieja vs rotura real re-ejecutando versión aprobada, y archivar paso tras 100–150 intentos sin avance.

- [2026-12-27 12:07 -03:00] 27/12 12:00: cortes abruptos del modelo + entrenamiento + vigilante (posible OOM); prueba fija 22/22 idéntica. Error nuevo en buscador: líneas sueltas fuera de funciones que revientan al importar. Práctica y diccionario agregados. Recomiendo: registrar cortes abruptos por marca de cierre faltante; pedir solo funciones y que el motor las inserte en base limpia; aviso separado cuando el archivo falla al cargarse.

- [2026-12-27 15:00 -03:00] 27/12 15:00: otro corte parcial (API + vigilantes auxiliares); caja negra forense agregada al vigilante. Prueba fija 22/22 (~88 s). Swap casi lleno pero RAM disponible 550-700 MB. Recomiendo: serializar avisos para no rozar límite de 32 procesos; adaptación dinámica por MemAvailable + conteo de procesos, no por swap global; priorizar motor de inserción solo de funciones antes que separar pruebas en fases.

- [2026-12-27 18:00] Bug en subpasos (se aprobaba solo por compilar/cargar y pisaba respaldo bueno). Arreglado: no se aprueba si borra funciones previas. Prueba fija 22/22 (~83 s). Recomiendo: reglas adicionales de no retroceder (exportaciones, nombre de archivo, carga sin error); Waix escribe solo la función nueva y el motor la inserta; vigilar falsos rechazos.

## 2026-12-27 21:00 -03:00
27/12 21:00: control de no retroceder sin falsos rechazos por ahora. Error repetido SyntaxError por comillas curvas; práctica y diccionario agregados. Prueba fija 22/22 idéntica (~102 s). Recomiendo: mostrar carácter exacto y línea en errores de token; pedir solo la función nueva y que el motor la inserte; incluir texto suelto en español en la práctica de comillas.

## 2026-12-28 00:05 -03:00
28/12 00:05: ampliación de la regla de no retroceder aplicada (rechaza si falta archivo, borra nombres/exportaciones o rompe prueba anterior). Probado 8/8 sin falsos rechazos. Prueba fija 22/22 (~54-60 s). Recomiendo: alerta en registro pasivo tras 3 rechazos iguales sin cambio real; cola en archivo local para emisor único de avisos; distinguir cambio intencional por documentación o override marcado.

- 2026-12-28 06:06 (-03:00): 28/12 06:00: alerta por racha de 3 rechazos iguales agregada al registro pasivo (solo avisa). Prueba fija 22/22 idéntica (~65 s). Práctica nueva para no repetir código fallido. Recomiendo: declaración explícita // CAMBIO_INTENCIONAL + actualización de prueba para cambios de contrato; pista de racha que apunte al motivo exacto; forzar rechazo de código idéntico y ofrecer la práctica

### 2026-12-28 09:00 (UTC-3)
28/12 09:00: regeneración única con temperatura 0,7 cuando el código es idéntico al fallido. Prueba fija 22/22 (diferencia de tiempo por ruido de memoria). ~20 % de intentos terminaban en repetición. Recomiendo: mantener 0,7 solo en la regeneración por ahora; escalar a pista tras 3 repeticiones idénticas; vigilar incoherencia y presión de memoria con temperatura más alta.

- [2026-12-28 15:40] 28/12 15:00: pista automática tras 2.ª repetición idéntica y escalado al mentor en la 3.ª. Prueba fija 22/22 (~100-113 s). Sesiones de entrenamiento en 0 por código suelto + pandas en buscador. Recomiendo: rotar tarea tras 3-4 sesiones en 0 aciertos; vigilar si las pistas llegan demasiado pronto; limpiar código suelto restaurando desde versión aprobada

- [2026-12-28 21:40] 28/12 21:00: filtro AST contra imports fuera de stdlib/local/instalados aplicado (9/9). Prueba fija 22/22 (~123-138 s). Recomiendo sugerencia breve de equivalente stdlib (opcional) y priorizar devolver turno al bucle de ejercicios; riesgo de bloqueo de código válido bajo.

## 2026-12-29T03:15:50.030Z (turno 2026-12-29 00)
28/12 23:59: pista graduada por rechazos de módulo inexistente (1.º motivo, 2.º pregunta, 3.º equivalente). Prueba fija 22/22 (~138-140 s). Recomiendo: mantener pregunta en el 2.º rechazo y medir; mapear numpy y parsers HTML/XML; contar rechazos por módulo+proyecto para evitar mezclas entre proyectos.

## 2026-12-29T06:17:58-03:00 (turno 2026-12-29 06)
29/12 06:00: tras dos sesiones de proyecto, una de ejercicio local (no suma intento de proyecto). Prueba fija 22/22 (~64 s). Bucle de ejercicios se detuvo por regla de proyectos pendientes, no por rotura. Recomiendo: mantener 1 ejercicio cada 3 sesiones y medir; preferir ejercicios relacionados con el error del proyecto; limitar a ejercicios guiados para respetar la prioridad de proyectos del usuario.

- 2026-12-29 09:40 -03: 29/12 09:00: 8 ejercicios guiados reales (7 aprobados; 8/8 fueron los aislados); el del buscador se repitió sin avance. Práctica JS creada para nombres no definidos. Prueba fija 22/22 (113→93 s).

## 2026-12-29 12:30 (hora de São Paulo)
- 29/12 12:00: batería desenchufada bajó de 99 % a 65 % en ~45 min; pico de carga llenó el swap y cortó acceso remoto. Prueba fija 22/22 en 98 s. Recomiendo reducir intensidad cuando la batería baje rápido sin cargador, forzar modo mínimo temprano ante picos de memoria y corregir primero los colores invertidos de la barra de batería.

## 2026-12-29 21:00 -03:00
29/12 21:00: colores de batería corregidos (9/9). Prueba fija 22/22 (294→124 s por carga). Subpaso cambió objetivo y se aprobó parcial. 13 avisos de cortes abruptos. Recomiendo: comprobar que subpaso no cambie contrato principal (sin exigir prueba completa); adaptación gradual (modo mínimo + intervalos más largos) con batería bajando y calor; registro mínimo de cierre ordenado + latido de recursos.

## 2027-01-01 21:00 -03:00
* 01/01/2027 21:00: subpasos ya no aceptan reemplazo de función exportada por otra distinta (10/10). Prueba fija 22/22 (~223-231 s). Dos cortes abruptos hoy. Recomiendo: corregir modo “solo agrega” solo en pasos que pidan eliminar, sin tocar 159 de golpe; priorizar proyecto de FitoGF sobre prácticas estancadas; distinguir cortes Android vs memoria con marca de cierre + último latido de recursos.

## 02/01/2027 00:25 -03:00
* [02/01/2027 00:25 -03:00] 01/01 23:59: modo de quitar código aplicado en una práctica (7/9 → 9/9); en copia aislada Waix escribió la función correcta al no ver el archivo anterior. Prueba fija 22/22 (~96→83 s). Recomiendo: detector de imports duplicados solo en uniones; extender modo quitar solo a tareas que lo declaren y tras validar el piloto; mostrar extracto de impresiones sobrantes (primeras + últimas líneas) en el mensaje de error.

## 2027-01-02 12:00 -03:00
- [2027-01-02 12:00 -03:00] 02/01 12:00: piloto de quitar código funcionó en entrenamiento (práctica terminada, física 4→7). Filtro de imports duplicados exactos en uniones Python (6/10→10/10, 42→1). Prueba fija 22/22. Recomiendo: exigir evidencia real (archivo creado o efecto observable) antes de aprobar ejercicios; pista + práctica corta para “lista vs. elemento” en titiritero; enriquecer latido de caja negra con MemAvailable, temperatura, batería y procesos para diagnosticar cortes.

## 2027-01-02 15:00 -03:00
- [2027-01-02 15:00 -03:00] 02/01 15:00: aprobación de ejercicios ahora exige evidencia real (herramientas + archivo si se pide). Se conservaron 57 y se rechazaron 8 en informes desde el 7/12. Prueba fija 22/22.
- [2027-01-02 15:00 -03:00] Recomiendo: enrutar ejercicios de generar archivo a herramientas solo con RAM suficiente; pista breve de “return + no redefinir importada” para titiritero; un solo reintento automático de ejercicio rechazado por falta de evidencia si hay recursos y pide archivo.
