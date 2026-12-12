#!/bin/bash

# Vamos a revisar si hay un archivo llamado datos.txt. Si no, creamelo.
if [ -s "datos.txt" ]; then echo 3; else touch datos.txt; fi
