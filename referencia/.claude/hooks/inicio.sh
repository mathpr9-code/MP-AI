#!/usr/bin/env bash
# SessionStart — o texto impresso entra no contexto do agente: bibliotecas, plano que vale, passo ativo e onde registrar.
set -u
cd "$(dirname "${BASH_SOURCE[0]}")/../.." || exit 1
py=python3; "$py" -c '' >/dev/null 2>&1 || py=python
PYTHONIOENCODING=utf-8 "$py" - <<'PY'
import json, pathlib, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "scripts")

req = pathlib.Path("requirements.txt")
if req.exists() and pathlib.Path("scripts/auditar.py").exists():
    from auditar import conferir_instalado, versao_instalada
    faltas = conferir_instalado(req.read_text(encoding="utf-8"), versao_instalada)
    if faltas:
        print("ATENÇÃO — o ambiente não bate com o requirements.txt; os testes e a auditoria não valem até corrigir:")
        for falta in faltas:
            print(f"  {falta}")
        print("  Corrija com: python -m pip install -r requirements.txt")

p = pathlib.Path("docs/plano-ativo.json")
if not p.exists():
    print("Sem docs/plano-ativo.json: nenhum passo ativo. Não edite nada antes de o Matheus aprovar um plano.")
    raise SystemExit(0)
plano = json.loads(p.read_text(encoding="utf-8"))
ativo = next(x for x in plano["passos"] if x["id"] == plano["passo_ativo"])
print(f"Passo ativo: {ativo['id']} — {ativo.get('nome') or ativo.get('titulo')} (estado: {ativo['estado']})")
print(f"Plano que vale: {plano.get('plano', 'não citado')}")
if pathlib.Path("scripts/conferir_instrucoes.py").exists():
    from conferir_instrucoes import plano_que_vale
    _, substitui, substituido_por = plano_que_vale(pathlib.Path(".").resolve())
    if substitui:
        print(f"  Ele substitui {substitui}: o que o plano antigo dizia não vale mais; siga só o novo.")
    if substituido_por:
        print(f"  ATENÇÃO — este plano foi substituído por {substituido_por}. Pare e avise o Matheus: o plano ativo aponta para um plano que não vale.")
print("Arquivos permitidos: " + ", ".join(ativo["arquivos_permitidos"]))
print("Ferramentas externas permitidas: " + (", ".join(ativo.get("ferramentas_permitidas", [])) or "nenhuma"))
print("Proposta, inteira (o autorizo libera o passo todo, então ela tem de dizer tudo o que será feito):")
for chave, texto in (ativo.get("proposta") or {"ausente": "o passo não tem proposta"}).items():
    print(f"  {chave}: {texto}")
print(f"Critério: {ativo['criterio']}")
aut = (ativo.get("autorizacao") or {}).get("texto", "")
print("Autorização do Matheus: " + ("autorizo (" + str(ativo['autorizacao'].get('em', '')) + ")" if aut.strip().lower() == "autorizo" else "AUSENTE — nenhuma edição ou comando que escreve até o Matheus escrever autorizo no plano"))
print("Registre a qualquer momento em: " + ", ".join(plano.get("sempre_editaveis", [])))
if pathlib.Path("docs/framework/VERSAO").exists():
    print("Framework para consulta: docs/framework/ (abra a parte do assunto; versão em docs/framework/VERSAO)")
print("Cite o passo ativo na primeira mensagem da sessão.")
PY
