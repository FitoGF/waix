# Prueba de Waix Dios en Kaggle

1. Cree o abra un Notebook de Kaggle y suba o copie el contenido de
   `waix_dios_kaggle.ipynb`. En **Settings → Accelerator**, elija GPU si está
   disponible o deje el acelerador desactivado para usar CPU. La disponibilidad
   y las cuotas de GPU dependen de Kaggle.
2. Active Internet en la configuración del Notebook para obtener el commit de
   `FitoGF/waix` y descargar su manifiesto y archivos; ejecute la celda. La
   adquisición usa la rama `master` fijada a un commit antes de descargar.
3. La prueba se ejecuta en un proceso temporal con `WAIX_OFFLINE=1` y seccomp
   bloqueando sockets y `io_uring`, también en sus subprocesos. Si el entorno
   no permite instalar el filtro, la ejecución falla en vez de continuar sin
   aislamiento. Requiere Linux x86_64 o aarch64, Python 3 y Git.
4. Descargue `reporte_kaggle.json` desde los archivos de salida del Notebook
   y comparta ese archivo con el Consejo de mentores. El reporte solo incluye
   hardware, perfil y motivo, versión, commit, origen y métricas agregadas;
   no incluye variables de entorno, rutas, IP, nombres de usuario ni errores
   detallados.

El perfil `pc-gpu` se selecciona si alguna GPU tiene al menos 8 GiB de VRAM y
la RAM total alcanza 12 GiB; en los demás casos se usa `nube`. Se activa una
copia del perfil verificado para la prueba. El reporte mide la prueba fija de
10 casos: no mide inferencia de modelos ni rendimiento de GPU.

Para ejecutar lo mismo desde una consola, con Internet habilitado durante la
adquisición:

```bash
python3 waix-dios/kaggle/correr_prueba_kaggle.py
```

## Validación local sin cuenta ni red

Desde la raíz de un checkout que incluya el cuaderno y el script:

```bash
python3 waix-dios/kaggle/correr_prueba_kaggle.py --modo-local
python3 -m unittest discover -s waix-dios/kaggle -p 'test_*.py'
```

El modo local comprueba que el cuaderno contenga el mismo código que el script,
verifica contra el manifiesto los archivos del checkout y ejecuta la prueba
aislada. Escribe `reporte_kaggle.json` en el directorio actual. Su `commit` es
el HEAD del checkout local, identificado como `checkout_local`: puede no ser un
commit de upstream y los hashes verifican los archivos actuales aunque haya
cambios locales. Para un reporte de upstream use la ejecución normal.

El manifiesto se obtiene del mismo commit que los archivos y SHA-256 detecta
discrepancias respecto a él; no es una firma independiente del manifiesto.
