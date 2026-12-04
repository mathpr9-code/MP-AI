#!/usr/bin/env bash
# T2 — arquivos e comandos que o agente não muda sozinho. Código 2 bloqueia (PreToolUse).
# Entrada: JSON do Claude Code em stdin (tool_name, tool_input.file_path ou tool_input.command).
set -u
input="$(cat)"
path="$(printf '%s' "$input" | python3 -c 'import sys,json;d=json.load(sys.stdin);print(d.get("tool_input",{}).get("file_path",""))' 2>/dev/null)"
cmd="$(printf '%s' "$input" | python3 -c 'import sys,json;d=json.load(sys.stdin);print(d.get("tool_input",{}).get("command",""))' 2>/dev/null)"
for p in "CLAUDE.md" "docs/plano-ativo.json" ".claude/" ".env.keys" "config/faixas.yaml"; do
  case "$path" in *"$p"*) echo "T2: $path é protegido; mudança só com aprovação registrada em docs/plano-ativo.json" >&2; exit 2;; esac
done
case "$cmd" in
  *"--no-verify"*|*"push --force"*|*"push -f"*|*".env.keys"*)
    echo "T2: comando bloqueado ($cmd): --no-verify, push --force e leitura de .env.keys são proibidos" >&2; exit 2;;
esac
exit 0
