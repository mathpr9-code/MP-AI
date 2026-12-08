#!/usr/bin/env bash
# Prova de bloqueio: cada trava tem de devolver código 2 no caso que ela protege.
set -u
falhas=0
check() { # $1 descrição, $2 json, $3 hook, $4 esperado
  printf '%s' "$2" | bash "$3" >/dev/null 2>&1; rc=$?
  if [ "$rc" -eq "$4" ]; then echo "ok   [$rc] $1"; else echo "FALHA[$rc!=$4] $1"; falhas=$((falhas+1)); fi
}
check "T2 bloqueia edição de CLAUDE.md"        '{"tool_name":"Edit","tool_input":{"file_path":"CLAUDE.md"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia edição de AGENTS.md"        '{"tool_name":"Edit","tool_input":{"file_path":"AGENTS.md"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia regra por caminho"          '{"tool_name":"Write","tool_input":{"file_path":".claude/rules/prompts.md"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia o plano aprovado citado"    '{"tool_name":"Edit","tool_input":{"file_path":"docs/plans/2026-12-04-referencia.md"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia o plano ativo"              '{"tool_name":"Edit","tool_input":{"file_path":"docs/plano-ativo.json"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia .env.keys"                  '{"tool_name":"Read","tool_input":{"file_path":"/x/.env.keys"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia git commit --no-verify"     '{"tool_name":"Bash","tool_input":{"command":"git commit --no-verify -m x"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia push --force"               '{"tool_name":"Bash","tool_input":{"command":"git push --force"}}' .claude/hooks/protegidos.sh 2
check "T2 deixa passar edição comum"           '{"tool_name":"Edit","tool_input":{"file_path":"src/mp_agent/x.py"}}' .claude/hooks/protegidos.sh 0
check "T2 deixa passar decisão nova"           '{"tool_name":"Write","tool_input":{"file_path":"docs/decisoes/2026-12-08-x.md"}}' .claude/hooks/protegidos.sh 0
check "T1 bloqueia arquivo fora do passo"      '{"tool_name":"Write","tool_input":{"file_path":"src/mp_agent/novo.py"}}' .claude/hooks/plano-ativo.sh 2
check "T1 deixa passar arquivo do passo"       '{"tool_name":"Edit","tool_input":{"file_path":"scripts/conferir_instrucoes.py"}}' .claude/hooks/plano-ativo.sh 0
check "T1 deixa passar sempre_editaveis"       '{"tool_name":"Write","tool_input":{"file_path":"docs/historico.md"}}' .claude/hooks/plano-ativo.sh 0
if [ "$falhas" -ne 0 ]; then echo "prova de bloqueio: $falhas falha(s)" >&2; exit 1; fi
echo "prova de bloqueio: todas as travas bloqueiam"
