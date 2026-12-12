#!/usr/bin/env bash
set -e
cd ~/waix

CMD="$1"
MSG="$2"

case "$CMD" in
  guardar)
    if [ -z "$MSG" ]; then
      echo "Error: falta mensaje de commit. Uso: waix-git.sh guardar \"mensaje\""
      exit 1
    fi
    echo "==> Verificando monitor..."
    if ! python ~/waix/bin/monitor.py; then
      echo "ERROR: monitor.py falló. No se realiza el commit."
      echo "usa: waix-git.sh revertir"
      exit 1
    fi
    mkdir -p ~/waix/conocimiento
    [ -f ~/.waix/lecciones.md ] && cp ~/.waix/lecciones.md ~/waix/conocimiento/
    [ -f ~/.waix/memoria.md ] && cp ~/.waix/memoria.md ~/waix/conocimiento/
    git add -A
    
    # Verificar que no haya archivos sensibles en staging
    SENSIBLES=$(git diff --cached --name-only | grep -Ei "keystore|\.env|token|client_secret|\.jsonl" || true)
    if [ -n "$SENSIBLES" ]; then
      echo "ERROR: Se detectaron archivos sensibles en el staging:"
      echo "$SENSIBLES"
      echo "Abortando commit."
      exit 1
    fi
    git commit -m "$MSG"
    ;;

  revertir)
    echo "==> Revirtiendo cambios a último commit bueno..."
    git stash -u || true
    git checkout -- .
    python -m py_compile bin/waix-api.py
    ~/waix/bin/restart-api.sh
    echo "Revertido y API reiniciada."
    ;;

  subir)
    if ! gh auth status >/dev/null 2>&1; then
      echo "GitHub CLI no autenticado."
      echo "Para autenticar: gh auth login"
      exit 1
    fi
    if ! git remote get-url origin >/dev/null 2>&1; then
      echo "Configurando remoto y subiendo repositorio con gh..."
      gh repo create waix --private --source=. --remote=origin --push || {
        git remote add origin "https://github.com/$(gh api user -q .login)/waix.git"
        git push -u origin main
      }
      exit 0
    fi
    gh auth setup-git; git push -u origin main
    ;;

  estado)
    echo "=== LOG (últimos 5) ==="
    git log --oneline -5 2>/dev/null || echo "(Sin commits aún)"
    echo "=== ESTADO ==="
    git status --short
    ;;

  *)
    echo "Uso: waix-git.sh {guardar \"msg\"|revertir|subir|estado}"
    exit 1
    ;;
esac
