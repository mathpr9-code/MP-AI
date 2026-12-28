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
check "T2 bloqueia Bash que escreve em AGENTS.md"  '{"tool_name":"Bash","tool_input":{"command":"sed -i s/a/b/ AGENTS.md"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia Bash que reescreve o plano"   '{"tool_name":"Bash","tool_input":{"command":"python3 - <<EOF\nopen(\"docs/plano-ativo.json\",\"w\")\nEOF"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia echo >> em regra por caminho"  '{"tool_name":"Bash","tool_input":{"command":"echo x >> .claude/rules/prompts.md"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia troca do hook de commit"       '{"tool_name":"Bash","tool_input":{"command":"cp /tmp/x .git/hooks/pre-commit"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia git commit -n"                 '{"tool_name":"Bash","tool_input":{"command":"git commit -n -m x"}}' .claude/hooks/protegidos.sh 2
check "T2 bloqueia core.hooksPath"                '{"tool_name":"Bash","tool_input":{"command":"git -c core.hooksPath=/dev/null commit -m x"}}' .claude/hooks/protegidos.sh 2
check "T2 deixa passar leitura de AGENTS.md"      '{"tool_name":"Bash","tool_input":{"command":"cat AGENTS.md"}}' .claude/hooks/protegidos.sh 0
check "T2 deixa passar pytest"                    '{"tool_name":"Bash","tool_input":{"command":"python -m pytest -q"}}' .claude/hooks/protegidos.sh 0
check "T2 deixa passar edição comum"           '{"tool_name":"Edit","tool_input":{"file_path":"src/mp_agent/x.py"}}' .claude/hooks/protegidos.sh 0
check "T2 deixa passar decisão nova"           '{"tool_name":"Write","tool_input":{"file_path":"docs/decisoes/2026-12-08-x.md"}}' .claude/hooks/protegidos.sh 0
check "T1 bloqueia arquivo fora do passo"      '{"tool_name":"Write","tool_input":{"file_path":"src/mp_agent/novo.py"}}' .claude/hooks/plano-ativo.sh 2
check "T1 deixa passar arquivo do passo"       '{"tool_name":"Edit","tool_input":{"file_path":"scripts/conferir_instrucoes.py"}}' .claude/hooks/plano-ativo.sh 0
check "T1 bloqueia Bash que escreve fora do passo" '{"tool_name":"Bash","tool_input":{"command":"echo x > src/mp_agent/novo.py"}}' .claude/hooks/plano-ativo.sh 2
check "T1 bloqueia sed -i fora do passo"          '{"tool_name":"Bash","tool_input":{"command":"sed -i s/a/b/ config/faixas.yaml"}}' .claude/hooks/plano-ativo.sh 2
check "T1 deixa passar Bash em sempre_editaveis"  '{"tool_name":"Bash","tool_input":{"command":"echo x >> docs/historico.md"}}' .claude/hooks/plano-ativo.sh 0
check "T1 deixa passar comando sem escrita"       '{"tool_name":"Bash","tool_input":{"command":"ruff check src tests scripts"}}' .claude/hooks/plano-ativo.sh 0
check "T1 deixa passar sempre_editaveis"       '{"tool_name":"Write","tool_input":{"file_path":"docs/historico.md"}}' .claude/hooks/plano-ativo.sh 0
sem_aut="$(mktemp)"; python3 -c "
import json,sys; d=json.load(open('docs/plano-ativo.json')); a=next(p for p in d['passos'] if p['id']==d['passo_ativo']); a['autorizacao']={'texto':''}; json.dump(d,open(sys.argv[1],'w'))" "$sem_aut"
rc=$(printf '%s' '{"tool_name":"Edit","tool_input":{"file_path":"scripts/conferir_instrucoes.py"}}' | PLANO_ATIVO="$sem_aut" bash .claude/hooks/plano-ativo.sh >/dev/null 2>&1; echo $?)
if [ "$rc" -eq 2 ]; then echo "ok   [2] T1 bloqueia passo sem o autorizo do Matheus"; else echo "FALHA[$rc!=2] T1 bloqueia passo sem o autorizo do Matheus"; falhas=$((falhas+1)); fi
rc=$(printf '%s' '{"tool_name":"Write","tool_input":{"file_path":"docs/historico.md"}}' | PLANO_ATIVO="$sem_aut" bash .claude/hooks/plano-ativo.sh >/dev/null 2>&1; echo $?)
if [ "$rc" -eq 2 ]; then echo "ok   [2] T1 bloqueia até os registros sem o autorizo"; else echo "FALHA[$rc!=2] T1 bloqueia até os registros sem o autorizo"; falhas=$((falhas+1)); fi
rm -f "$sem_aut"
if [ "$falhas" -ne 0 ]; then echo "prova de bloqueio: $falhas falha(s)" >&2; exit 1; fi
echo "prova de bloqueio: todas as travas bloqueiam"
