#!/usr/bin/env bash
# T2 — entrada do hook PreToolUse; a regra está em trava.py. Só o código 2 bloqueia no Claude Code: qualquer outro erro
# (sem Python, arquivo faltando, falha do script) também vira 2 aqui, porque trava que falha não pode liberar.
aqui="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for py in python3 python py; do
  if "$py" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
    "$py" "$aqui/trava.py" t2 && exit 0
    exit 2
  fi
done
echo "T2: Python 3.10 ou mais novo não encontrado; tudo bloqueado até instalar" >&2
exit 2
