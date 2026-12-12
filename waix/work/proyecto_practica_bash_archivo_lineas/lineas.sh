#!/bin/bash
echo "tren,luna,mar" | tr ',' '\n' > f.txt
wc -l < f.txt
