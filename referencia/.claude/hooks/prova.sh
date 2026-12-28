#!/usr/bin/env bash
# Prova de bloqueio: os casos estão em prova.py (o que tem de bloquear e o que tem de passar).
aqui="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for py in python3 python py; do
  if "$py" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then exec "$py" "$aqui/prova.py"; fi
done
echo "prova de bloqueio: Python 3.10 ou mais novo não encontrado" >&2; exit 1
