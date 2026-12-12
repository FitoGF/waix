#!/bin/bash
if [ "$1" == "-M" ]; then
    shift
    echo "$*" | tr '[:lower:]' '[:upper:]' | sed 's/ /, /g'
else
    echo "$*" | sed 's/ /, /g'
fi
