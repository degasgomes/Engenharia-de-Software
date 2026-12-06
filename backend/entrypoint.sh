#!/bin/sh
set -e
python manage.py migrate --noinput
# M-07: os dados de exemplo (com as contas de demonstração do README) só entram quando se pede,
# e só numa base de dados vazia. O docker compose pede; a imagem de produção não.
if [ "${CARREGAR_DADOS_EXEMPLO:-0}" = "1" ] && ! python manage.py shell -c "from contas.models import Utilizador; import sys; sys.exit(0 if Utilizador.objects.exists() else 1)"; then
  python manage.py loaddata dados_exemplo
fi
exec "$@"
