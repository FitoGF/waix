#!/bin/sh
set -eu

SSH_DIR="${HOME}/.ssh"
KEY_PATH="${SSH_DIR}/id_ed25519_github"
PUB_PATH="${KEY_PATH}.pub"

mkdir -p "${SSH_DIR}"
chmod 700 "${SSH_DIR}"

if [ -f "${KEY_PATH}" ] || [ -f "${PUB_PATH}" ]; then
    echo "Llave SSH ya existe en ${KEY_PATH}. No se generó ninguna nueva." >&2
    exit 0
fi

ssh-keygen -t ed25519 -C "correo@ejemplo.com" -f "${KEY_PATH}" -N ""
chmod 600 "${KEY_PATH}"
chmod 644 "${PUB_PATH}"
