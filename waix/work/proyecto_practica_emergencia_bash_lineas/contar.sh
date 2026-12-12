#!/bin/bash

# Contar la cantidad de líneas del archivo datos.txt.
if [ -s "datos.txt" ]; then 
    echo `wc -l < datos.txt | tr '[:lower:]' '[:upper:]'` 
else 
    exit 1
fi
