#!/bin/bash

# Verifica la conexión con ssh -T git@github.com
ssh -T "git@github.com" &> /dev/null

if [ $? -eq 0 ]; then
    echo "SSH connection successful"
else
    # Si no se ha podido conectar, muestra el error y termina el script
    echo "Error: SSH connection failed."
fi

# Esperar hasta que GitHub diga 'Hi USUARIO_GITHUB'
while true; do
    read -p "¿Qué quieres hacer? (1) Verificar SSH con public key. 2) Salir" opcion

    case $opcion in
        1)
            ssh -T "git@github.com"
            ;;
        *)
            echo "Saliendo..."
            exit 0
            ;;
    esac

done
