#!/bin/bash

# Uso los pasos de la lista 03 en el paso de la lista 05.
if [ -e "datos.txt" ]; then 
    echo `wc -l < datos.txt | tr '[:lower:]' '[:upper:]'`  
else 
    exit
fi
