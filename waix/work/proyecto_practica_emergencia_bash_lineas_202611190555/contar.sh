#!/bin/bash

# Vamos a contar las líneas del archivo datos.txt.
if [ -s "datos.txt" ]; then
    echo `wc -l < datos.txt | tr '[:lower:]' '[:upper:]'` 
else
    exit 1 # Si el archivo no existe o se esconde, devuelvo un error.
fi
