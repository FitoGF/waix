#!/bin/bash

# Guardo el número de líneas del archivo datos.txt.
wc -l < datos.txt | tr '[:lower:]' '[:upper:]'
