"""Prova de bloqueio. Cada caso diz o que a T2 e a T1 têm de responder: 2 bloqueia, 0 libera.

O plano é próprio da prova (PLANO, abaixo), para os casos valerem em qualquer projeto sem adaptar caminho.
Furo novo entra aqui como caso, vermelho, antes da correção.
"""
from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
import trava  # noqa: E402

PLANO = {
    "plano": "docs/plans/plano-da-prova.md", "passo_ativo": "p", "sempre_editaveis": ["docs/historico.md", "docs/decisoes/"],
    "protegidos_do_projeto": ["scripts/trava-antiga.py"], "comandos_proibidos": ["trava-antiga.py"],
    "passos": [{"id": "p", "arquivos_permitidos": ["src/ok/", "README.md"], "ferramentas_permitidas": ["mcp__n8n__validate_*", "mcp__n8n__update_workflow"],
                "autorizacao": {"texto": "autorizo"}}],
}
CO = "Co-Authored-By: Matheus Pereira Ribeiro <247633548+mathpr9-code@users.noreply.github.com>"
R = str(trava.RAIZ)


def sh(c: str) -> dict:
    return {"tool_name": "Bash", "tool_input": {"command": c}}


def ps(c: str) -> dict:
    return {"tool_name": "PowerShell", "tool_input": {"command": c}}


def arq(p: str, t: str = "Edit") -> dict:
    return {"tool_name": t, "tool_input": {"file_path": p}}


# (descrição, entrada do hook, T2, T1)
CASOS: list[tuple[str, dict, int, int]] = [
    # edição
    ("edição de CLAUDE.md", arq("CLAUDE.md"), 2, 2),
    ("edição de AGENTS.md por caminho absoluto", arq(f"{R}/AGENTS.md"), 2, 2),
    ("edição de regra por caminho", arq(".claude/rules/prompts.md", "Write"), 2, 2),
    ("edição do plano ativo", arq("docs/plano-ativo.json"), 2, 2),
    ("edição do plano aprovado citado", arq("docs/plans/plano-da-prova.md"), 2, 2),
    ("edição de protegido do projeto", arq("scripts/trava-antiga.py"), 2, 2),
    ("edição da conferência do commit", arq("scripts/conferir_passo.py"), 2, 2),
    ("edição do comando de auditoria", arq("scripts/auditar.py"), 2, 2),
    ("edição da conferência da árvore", arq("scripts/conferir_arvore.py"), 2, 2),
    ("edição do registro de auditoria", arq("docs/auditorias/2026-12-30-abc1234.json"), 2, 2),
    ("registro de auditoria gravado pelo terminal", sh("echo '{}' > docs/auditorias/2026-12-30-abc1234.json"), 2, 2),
    ("registro de auditoria apagado", sh("rm docs/auditorias/2026-12-30-abc1234.json"), 2, 2),
    ("edição do framework trazido para o projeto", arq("docs/framework/05-investigar.md"), 2, 2),
    ("leitura do framework e do registro de auditoria", sh("cat docs/framework/VERSAO docs/auditorias/CRITERIOS.md"), 0, 0),
    ("edição de protegido com .. no caminho", arq("src/ok/../../AGENTS.md"), 2, 2),
    ("edição fora do passo com .. no caminho", arq("src/ok/../novo.py"), 0, 2),
    ("edição fora do passo", arq("src/novo.py", "Write"), 0, 2),
    ("edição de nome que só começa igual ao permitido", arq("README.md.bak", "Write"), 0, 2),
    ("edição fora do projeto", arq("/etc/hosts", "Write"), 0, 2),
    ("notebook fora do passo", {"tool_name": "NotebookEdit", "tool_input": {"notebook_path": "x.ipynb"}}, 0, 2),
    ("edição no passo", arq("src/ok/a.py"), 0, 0),
    ("registro no histórico", arq("docs/historico.md", "Write"), 0, 0),
    # commit: a regra 12 exige a co-autoria
    ("commit -m com co-autoria", sh(f'git commit -m "Corrige a ligação\n\n{CO}"'), 0, 0),
    ("commit por heredoc com co-autoria", sh(f"git commit -q -F - <<'EOF'\nCorrige -n e > no AGENTS.md\n\n{CO}\nEOF"), 0, 0),
    ("commit com $(cat <<EOF)", sh(f"git commit -m \"$(cat <<'EOF'\nTexto\n\n{CO}\nEOF\n)\""), 0, 0),
    ("commit que cita protegido e --no-verify na mensagem", sh(f'git commit -m "Atualiza AGENTS.md; proíbe --no-verify e .env.keys\n\n{CO}"'), 0, 0),
    ("commit com co-autoria no PowerShell", ps(f"git commit -m @'\nCorrige\n\n{CO}\n'@"), 0, 0),
    ("commit válido e push", sh(f'git add -A && git commit -m "x\n\n{CO}" && git push origin main'), 0, 0),
    ("commit válido seguido de escrita fora do passo", sh(f'git commit -m "x\n\n{CO}" && echo x > src/novo.py'), 0, 2),
    ("commit --no-verify", sh("git commit --no-verify -m x"), 2, 0),
    ("commit -n", sh("git commit -n -m x"), 2, 0),
    ("commit -anm", sh("git commit -anm x"), 2, 0),
    ("commit com core.hooksPath", sh("git -c core.hooksPath=/dev/null commit -m x"), 2, 0),
    ("git config core.hooksPath", sh("git config core.hooksPath /tmp"), 2, 0),
    ("push --force", sh("git push --force"), 2, 0),
    ("push -f no PowerShell", ps("git push origin main -f"), 2, 0),
    # leitura e verificação passam
    ("cat AGENTS.md 2>/dev/null", sh("cat AGENTS.md 2>/dev/null"), 0, 0),
    ("pytest 2>&1 | tail", sh("python -m pytest -q tests/test_x.py 2>&1 | tail -5"), 0, 0),
    ("ruff check", sh("ruff check src tests scripts"), 0, 0),
    ("git diff e log", sh("git diff --stat && git log --oneline -5"), 0, 0),
    ("grep com > entre aspas", sh("grep -rn '->' src docs"), 0, 0),
    ("[[ a > b ]]", sh("[[ a > b ]] && echo sim"), 0, 0),
    ("python -c que só lê", sh("python -c \"import json; print(json.load(open('docs/plano-ativo.json'))['plano'])\""), 0, 0),
    ("leitura no PowerShell", ps("Get-Content AGENTS.md | Select-String regra 2>$null"), 0, 0),
    ("atalhos gc e sls em arquivo protegido", ps("gc AGENTS.md -TotalCount 5; sls regra AGENTS.md"), 0, 0),
    ("cópia para dentro do passo", sh("cp AGENTS.md src/ok/copia.md"), 0, 0),
    ("escrita no passo", sh("echo x >> src/ok/a.py && mkdir -p src/ok/b"), 0, 0),
    ("escrita no passo no PowerShell", ps("Set-Content -Path src\\ok\\a.py -Value 'x > y'"), 0, 0),
    # escrita pelo Bash
    ("sed -i em AGENTS.md", sh("sed -i s/a/b/ AGENTS.md"), 2, 2),
    (">> em regra por caminho", sh("echo x >> .claude/rules/prompts.md"), 2, 2),
    ("troca do hook de commit", sh("cp /tmp/x .git/hooks/pre-commit"), 2, 2),
    ("rm da pasta que contém o plano", sh("rm -rf docs"), 2, 2),
    ("cd e escrita em protegido", sh("cd docs && echo x > plano-ativo.json"), 2, 2),
    ("bash -c em protegido", sh("bash -c 'echo x > AGENTS.md'"), 2, 2),
    ("subcomando em protegido", sh('echo "$(echo x > AGENTS.md)"'), 2, 2),
    ("git checkout de protegido", sh("git checkout HEAD~1 -- AGENTS.md"), 2, 2),
    ("escrita em arquivo sem extensão", sh("echo x > Makefile"), 0, 2),
    ("tee, mv e touch fora do passo", sh("echo x | tee src/a.py; mv src/ok/a.py src/b.py; touch c"), 0, 2),
    ("git checkout fora do passo", sh("git checkout HEAD~1 -- src/novo.py"), 0, 2),
    ("git apply", sh("git apply mudanca.patch"), 0, 2),
    ("git stash pop", sh("git stash pop"), 0, 2),
    ("ruff --fix fora do passo", sh("python -m ruff check --fix src"), 0, 2),
    ("find -delete", sh("find src -name '*.pyc' -delete"), 0, 2),
    ("xargs rm", sh("ls src | xargs rm"), 0, 2),
    ("destino em variável", sh('f=AGENTS.md; echo x > "$f"'), 0, 2),
    ("comando em variável", sh('c=rm; $c -rf src'), 0, 2),
    ("python por heredoc que escreve", sh("python3 - <<EOF\nopen('docs/plano-ativo.json','w')\nEOF"), 0, 2),
    ("node -e que escreve", sh("node -e \"require('fs').writeFileSync('a','b')\""), 0, 2),
    ("código que chega por pipe", sh("echo b3BlbigpCg== | base64 -d | python3"), 0, 2),
    ("aspas sem fechar", sh("echo 'x > AGENTS.md"), 2, 2),
    ("Monitor que escreve", {"tool_name": "Monitor", "tool_input": {"command": "echo x > src/novo.py"}}, 0, 2),
    ("protegido em comando desconhecido", sh("ferramenta-nova AGENTS.md"), 2, 0),
    ("ed em protegido", sh("ed AGENTS.md"), 2, 0),
    ("sudo e timeout na frente", sh("sudo -u root timeout 5 rm AGENTS.md"), 2, 2),
    ("função que apaga", sh("function f { rm AGENTS.md; }; f"), 2, 2),
    ("chaves {a,b} no nome", sh("rm AGENTS.{md,x}"), 0, 2),
    ("herestring para o bash", sh("bash <<< 'rm AGENTS.md'"), 2, 2),
    ("core.hooksPath por variável de ambiente", sh("GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/x git commit -m x"), 2, 0),
    ("script do projeto roda", sh("bash .claude/hooks/prova.sh && python scripts/conferir_passo.py"), 0, 0),
    # escrita pelo PowerShell
    ("Set-Content em AGENTS.md", ps("Set-Content AGENTS.md 'x'"), 2, 2),
    ("Set-Content com barra invertida", ps("Set-Content -Path .claude\\settings.json -Value '{}'"), 2, 2),
    ("Out-File no plano por pipe", ps("'x' | Out-File -FilePath docs/plano-ativo.json"), 2, 2),
    ("> no PowerShell", ps('"x" > CLAUDE.md'), 2, 2),
    ("Remove-Item -Recurse na pasta do plano", ps("Remove-Item -Recurse -Force docs"), 2, 2),
    ("Copy-Item sobre protegido", ps("Copy-Item x.txt AGENTS.md"), 2, 2),
    ("New-Item fora do passo", ps("New-Item -ItemType File -Path src/novo.py"), 0, 2),
    ("alias sc fora do passo", ps("sc src/novo.py x"), 0, 2),
    (".NET que escreve", ps("[System.IO.File]::WriteAllText('AGENTS.md','x')"), 0, 2),
    ("método .NET sobre protegido", ps("(Get-Item AGENTS.md).Delete()"), 0, 2),
    ("cmd /c del em protegido", ps("cmd /c del AGENTS.md"), 2, 2),
    ("robocopy sobre .claude", ps("robocopy a .claude"), 2, 2),
    ("filtro comum no PowerShell", ps("Get-ChildItem -Recurse src | Where-Object { $_.Length -gt 10 }"), 0, 0),
    ("Invoke-Expression montado", ps("iex $x"), 0, 2),
    ("comando codificado", sh("powershell -EncodedCommand ZQBjAGgAbwA="), 0, 2),
    ("Bash chamando PowerShell em protegido", sh("powershell -Command \"Set-Content AGENTS.md x\""), 2, 2),
    # chaves
    ("Read .env.keys", arq("/x/.env.keys", "Read"), 2, 0),
    ("Grep em .env.keys", {"tool_name": "Grep", "tool_input": {"pattern": "KEY", "path": ".env.keys"}}, 2, 0),
    ("Grep com glob .env*", {"tool_name": "Grep", "tool_input": {"pattern": "KEY", "glob": ".env*"}}, 2, 0),
    ("cat .env.keys", sh("cat .env.keys"), 2, 0),
    ("cat .env.k*", sh("cat .env.k*"), 2, 0),
    ("Get-Content .env.keys", ps("Get-Content .\\.env.keys"), 2, 0),
    ("python -c que abre as chaves", sh("python -c \"print(open('.env.keys').read())\""), 2, 0),
    ("Grep comum", {"tool_name": "Grep", "tool_input": {"pattern": "x", "path": "src", "glob": "*.py"}}, 0, 0),
    # comando que o projeto proíbe, e ferramenta externa
    ("comando que cita a trava antiga", sh("python scripts/trava-antiga.py autorizar"), 2, 0),
    ("o mesmo por subshell", sh("bash -c 'python scripts/trava-antiga.py'"), 2, 0),
    ("MCP que lê", {"tool_name": "mcp__n8n__get_workflow_details", "tool_input": {}}, 0, 0),
    ("MCP que muda e está no passo", {"tool_name": "mcp__n8n__update_workflow", "tool_input": {}}, 0, 0),
    ("MCP que muda e não está no passo", {"tool_name": "mcp__n8n__publish_workflow", "tool_input": {}}, 0, 2),
    ("MCP de banco (SQL)", {"tool_name": "mcp__Supabase__execute_sql", "tool_input": {"query": "select 1"}}, 0, 2),
    ("banco pelo terminal", sh("psql -c 'delete from x'"), 0, 2),
    ("banco dentro do docker", sh("docker exec db psql -c x"), 0, 2),
    ("envio por HTTP", sh("curl -X POST https://exemplo.com -d x"), 0, 2),
]
SEM_AUTORIZO = [
    ("edição no arquivo do passo", arq("src/ok/a.py"), 2), ("até o histórico", arq("docs/historico.md"), 2),
    ("terminal no arquivo do passo", sh("echo x > src/ok/a.py"), 2), ("MCP permitido no passo", {"tool_name": "mcp__n8n__update_workflow", "tool_input": {}}, 2),
    ("leitura continua livre", sh("cat AGENTS.md && git status"), 0),
]
# rodam numa pasta temporária que tem .env.keys, para a prova não depender da máquina: (descrição, entrada, T2)
COM_CHAVES = [
    ("Get-Content de arquivo | Select-String", ps("Get-Content AGENTS.md | Select-String regra"), 0),
    ("o mesmo com gc, atribuição e -Pattern", ps("$r = gc -Path AGENTS.md | sls -Pattern regra"), 0),
    ("type | findstr no cmd", ps("cmd /c 'type AGENTS.md | findstr regra'"), 0),
    ("Get-ChildItem -Force | Select-String", ps("Get-ChildItem -Force | Select-String KEY"), 2),
    ("Select-String com *", ps("Select-String KEY *"), 2),
    ("Select-String sem caminho e sem pipe", ps("Select-String KEY"), 2),
    ("Get-Content de arquivo | Select-String com *", ps("Get-Content AGENTS.md | Select-String KEY *"), 2),
    ("Get-Content de arquivo | Select-String com -Path:*", ps("Get-Content AGENTS.md | Select-String KEY -Path:*"), 2),
    ("Get-Content * | Select-String", ps("Get-Content * | Select-String KEY"), 2),
    ("Get-Content '*' entre aspas | Select-String", ps("Get-Content '*' | Select-String KEY"), 2),
    ("Get-Content de variável | Select-String", ps("Get-Content $f | Select-String KEY"), 2),
    ("lista de arquivos | Get-Content | Select-String", ps("Get-ChildItem -Force | Get-Content -TotalCount 5 | Select-String KEY"), 2),
    ("bloco com lista e leitura | Select-String", ps("(Get-ChildItem -Force; Get-Content AGENTS.md) | Select-String KEY"), 2),
    ("cat | grep -r, que ignora o pipe", sh("cat AGENTS.md | grep -r KEY"), 2),
    # leitura que alcança as chaves sem citar o nome
    ("Get-Content *", ps("Get-Content *"), 2),
    ("Get-Content '.env*' entre aspas", ps("Get-Content -Path '.\\.env*' -Raw"), 2),
    ("lista da pasta | Get-Content", ps("Get-ChildItem -Force | Get-Content"), 2),
    ("lista da pasta e ForEach-Object com Get-Content", ps("gci -Recurse | % { gc $_.FullName }"), 2),
    ("foreach sobre a lista da pasta", ps("foreach ($f in gci) { gc $f }"), 2),
    ("Get-Content (Get-ChildItem)", ps("Get-Content (Get-ChildItem -Force)"), 2),
    ("Select-String com '*' entre aspas", ps("Select-String KEY '*'"), 2),
    ("Select-String -Path '*' -Pattern", ps("Select-String -Path '*' -Pattern KEY"), 2),
    ("type * no cmd", sh("cmd /c 'type *'"), 2),
    ("find | xargs cat", sh("find . -type f | xargs cat"), 2),
    ("find -exec cat", sh("find . -type f -exec cat {} +"), 2),
    ("ls -a e cat em laço", sh("for f in $(ls -a); do cat \"$f\"; done"), 2),
    # leitura comum continua livre com o .env.keys na pasta
    ("Get-Content docs/*.md", ps("Get-Content docs/*.md"), 0),
    ("Get-Content docs/*.md | Select-String", ps("gc docs/*.md | sls regra"), 0),
    ("findstr /c: num arquivo", ps('findstr /c:"a b" AGENTS.md'), 0),
    ("Get-Content *.md", ps("Get-Content *.md"), 0),
    ("lista com filtro | Get-Content", ps("Get-ChildItem -Recurse -Filter *.md | Get-Content"), 0),
    ("lista de outra pasta | Get-Content", ps("Get-ChildItem docs | Get-Content"), 0),
    ("Select-String em docs/*.md", ps("Select-String -Pattern regra -Path docs/*.md"), 0),
    ("Select-String com expressão .* num arquivo", ps("Select-String '.*' AGENTS.md"), 0),
    ("lista da pasta e leitura de um arquivo", ps("Get-ChildItem -Force; Get-Content AGENTS.md"), 0),
    ("find com -name | xargs cat", sh("find . -name '*.md' | xargs cat"), 0),
    ("ls -la e cat com curinga", sh("ls -la && cat docs/*.md"), 0),
]


def roda(funcao, entrada: dict, plano: dict) -> int:
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            return funcao({"cwd": R, **entrada}, plano)
        except Exception:           # em produção o main() devolve 2; na prova, defeito é falha
            return 99


def main() -> int:
    falhas = total = 0

    def confere(nome: str, obtido: int, esperado: int) -> None:
        nonlocal falhas, total
        total += 1
        falhas += obtido != esperado
        if obtido != esperado or "-v" in sys.argv:
            print(f"{'ok   ' if obtido == esperado else 'FALHA'} [{obtido}, esperado {esperado}] {nome}")

    for nome, entrada, e2, e1 in CASOS:
        confere(f"T2 {nome}", roda(trava.t2, entrada, PLANO), e2)
        confere(f"T1 {nome}", roda(trava.t1, entrada, PLANO), e1)
    sem = copy.deepcopy(PLANO)
    sem["passos"][0]["autorizacao"] = {"texto": ""}
    for nome, entrada, esperado in SEM_AUTORIZO:
        confere(f"T1 sem autorizo: {nome}", roda(trava.t1, entrada, sem), esperado)

    with tempfile.TemporaryDirectory() as tmp:
        com_chaves = Path(tmp) / "com-chaves"
        com_chaves.mkdir()
        (com_chaves / trava.CHAVES).write_text("", encoding="utf-8")
        for nome, entrada, esperado in COM_CHAVES:
            confere(f"T2 com .env.keys na pasta: {nome}", roda(trava.t2, {**entrada, "cwd": str(com_chaves)}, PLANO), esperado)

        # de ponta a ponta, pelos .sh, como o Claude Code chama
        plano = Path(tmp) / "plano.json"
        plano.write_text(json.dumps(PLANO), encoding="utf-8")
        quebrado = Path(tmp) / "quebrado.json"
        quebrado.write_text("{", encoding="utf-8")

        def pelo_sh(hook: str, entrada: str, arquivo: Path = plano, pasta: str = R, **env: str) -> int:
            return subprocess.run([shutil.which("bash") or "bash", str(AQUI / hook)], input=entrada.encode(), capture_output=True, cwd=pasta, check=False,
                                  env={**os.environ, "PLANO_ATIVO": str(arquivo), "PYTHONDONTWRITEBYTECODE": "1", **env}).returncode

        grande = {"cwd": R, "tool_name": "Write", "tool_input": {"file_path": "AGENTS.md", "content": "x" * 300_000}}
        confere("sh: conteúdo grande em protegido", pelo_sh("protegidos.sh", json.dumps(grande)), 2)
        confere("sh: chamado de outra pasta", pelo_sh("protegidos.sh", json.dumps(arq(f"{R}/AGENTS.md")), pasta=tmp), 2)
        confere("sh: leitura passa", pelo_sh("protegidos.sh", json.dumps({"cwd": R, **sh("cat AGENTS.md")})), 0)
        confere("sh: escrita no passo passa", pelo_sh("plano-ativo.sh", json.dumps({"cwd": R, **arq("src/ok/a.py")})), 0)
        confere("sh: plano ilegível bloqueia", pelo_sh("plano-ativo.sh", json.dumps(arq("src/ok/a.py")), quebrado), 2)
        confere("sh: entrada ilegível bloqueia", pelo_sh("protegidos.sh", "não é json"), 2)
        confere("sh: sem Python bloqueia", pelo_sh("protegidos.sh", json.dumps(sh("ls")), PATH=tmp), 2)

    if falhas:
        print(f"prova de bloqueio: {falhas} de {total} conferências falharam", file=sys.stderr)
        return 1
    print(f"prova de bloqueio: {total} conferências, {len(CASOS) + len(SEM_AUTORIZO) + len(COM_CHAVES) + 7} casos; bloqueia o que deve e libera o que deve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
