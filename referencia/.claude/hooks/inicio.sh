#!/usr/bin/env bash
# SessionStart — o texto impresso entra no contexto do agente: passo ativo, plano citado e onde registrar.
set -u
cd "$(dirname "${BASH_SOURCE[0]}")/../.." || exit 1
py=python3; "$py" -c '' >/dev/null 2>&1 || py=python
PYTHONIOENCODING=utf-8 "$py" - <<'PY'
import json, pathlib
p = pathlib.Path("docs/plano-ativo.json")
if not p.exists():
    print("Sem docs/plano-ativo.json: nenhum passo ativo. Não edite nada antes de o Matheus aprovar um plano.")
    raise SystemExit(0)
plano = json.loads(p.read_text(encoding="utf-8"))
ativo = next(x for x in plano["passos"] if x["id"] == plano["passo_ativo"])
print(f"Passo ativo: {ativo['id']} — {ativo.get('nome') or ativo.get('titulo')} (estado: {ativo['estado']})")
print(f"Plano: {plano.get('plano', 'não citado')}")
print("Arquivos permitidos: " + ", ".join(ativo["arquivos_permitidos"]))
print("Ferramentas externas permitidas: " + (", ".join(ativo.get("ferramentas_permitidas", [])) or "nenhuma"))
print("Proposta, inteira (o autorizo libera o passo todo, então ela tem de dizer tudo o que será feito):")
for chave, texto in (ativo.get("proposta") or {"ausente": "o passo não tem proposta"}).items():
    print(f"  {chave}: {texto}")
print(f"Critério: {ativo['criterio']}")
aut = (ativo.get("autorizacao") or {}).get("texto", "")
print("Autorização do Matheus: " + ("autorizo (" + str(ativo['autorizacao'].get('em', '')) + ")" if aut.strip().lower() == "autorizo" else "AUSENTE — nenhuma edição ou comando que escreve até o Matheus escrever autorizo no plano"))
print("Registre a qualquer momento em: " + ", ".join(plano.get("sempre_editaveis", [])))
print("Cite o passo ativo na primeira mensagem da sessão.")
PY
