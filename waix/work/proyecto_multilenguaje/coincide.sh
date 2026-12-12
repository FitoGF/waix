#!/bin/sh
# coincide.sh: PATTERN WORD
# PATTERN: espacios y letras o _
# WORD: letras

pattern="$1"
word="$2"

# Convertir a minúsculas
pattern=$(printf '%s' "$pattern" | tr '[:upper:]' '[:lower:]')
word=$(printf '%s' "$word" | tr '[:upper:]' '[:lower:]')

# Contar tokens del patrón
set -- $pattern
npat=$#

# Contar letras de word
nword=$(printf '%s' "$word" | wc -c)

# Si no coinciden en longitud, no coincide
if [ "$npat" -ne "$nword" ]; then
    echo 0
    exit 0
fi

# Recorrer cada posición
i=0
for p in $pattern; do
    i=$((i + 1))
    # Extraer la letra de word en posición i
    letter=$(printf '%s' "$word" | cut -c$i)
    if [ "$p" != "_" ]; then
        if [ "$p" != "$letter" ]; then
            echo 0
            exit 0
        fi
    fi
done

echo 1
exit 0
