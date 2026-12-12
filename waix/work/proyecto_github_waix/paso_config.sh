#!/bin/bash

# Asegurar que el directorio .ssh exista
mkdir -p ~/.ssh

# Crear el archivo de configuración si no existe
touch ~/.ssh/config

# Ajustar permisos recomendados para SSH
chmod 700 ~/.ssh
chmod 600 ~/.ssh/config

# Verificar si el bloque ya existe para evitar duplicados
if ! grep -q "Host github.com" ~/.ssh/config; then
    # Agregar el bloque al final del archivo
    cat >> ~/.ssh/config << 'EOF'

Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github
EOF
fi
