#!/bin/sh
set -e

SRC=~/waix/work/proyecto_github_waix/.gitignore
DST=~/waix/.gitignore
BAK_DIR=~/waix
DATE=$(date +%Y%m%d-%H%M%S)
BAK="${BAK_DIR}/.gitignore.bak-${DATE}"

# Ensure source exists
if [ ! -f "$SRC" ]; then
    echo "Source $SRC not found" >&2
    exit 1
fi

# Backup existing .gitignore if it exists, avoiding overwrite
if [ -f "$DST" ]; then
    # If backup with same timestamp somehow exists, append a counter
    COUNTER=1
    while [ -e "$BAK" ]; do
        BAK="${BAK_DIR}/.gitignore.bak-${DATE}-${COUNTER}"
        COUNTER=$((COUNTER + 1))
    done
    cp "$DST" "$BAK"
    echo "Backed up $DST to $BAK"
fi

# Copy approved .gitignore
cp "$SRC" "$DST"
echo "Copied $SRC to $DST"
