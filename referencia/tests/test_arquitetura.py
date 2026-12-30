"""T4 — testes de arquitetura: o código não pode divergir do desenho do framework."""
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]


def test_extrator_nao_tem_campo_de_decisao():
    from mp_agent.conversa import Apontamento, Trecho

    proibidos = {"posicao", "position", "proximo_passo", "next_step", "transferir", "transfer", "movimento", "conduta", "confianca", "assunto", "escopo", "efeito"}
    campos = set(Trecho.__dataclass_fields__)
    assert not (campos & proibidos), f"o extrator ganhou atribuição de decisão: {campos & proibidos}"
    # a ligação do modelo só aponta um id da lista fechada e uma resposta admitida; nada mais
    assert set(Apontamento.__dataclass_fields__) == {"trecho", "alvo", "resposta"}


def test_limiares_vem_do_arquivo_nao_do_codigo():
    fonte = (RAIZ / "src" / "mp_agent" / "faixas.py").read_text(encoding="utf-8")
    assert not re.search(r"a_favor\s*=\s*0\.\d", fonte), "limiar fixo no código; deve vir de config/faixas.yaml"
    assert (RAIZ / "config" / "faixas.yaml").exists()


def test_plano_ativo_tem_passo_arquivos_criterio_e_estado():
    plano = json.loads((RAIZ / "docs" / "plano-ativo.json").read_text(encoding="utf-8"))
    ativo = next(p for p in plano["passos"] if p["id"] == plano["passo_ativo"])
    assert ativo["arquivos_permitidos"] and ativo["criterio"]
    assert ativo["estado"] in plano["estados_validos"]
    assert ativo["autorizacao"]["texto"] == "autorizo" and ativo["proposta"]["por_que"]


def test_toda_fronteira_tem_caso():
    # F3 carregar_contexto, F4 verificar_traducao, F4b verificar_ligacao, F5 e F9 aplicar_decisao,
    # F8 verificar_redacao, decisão por sinais decidir_campo
    testes = "\n".join(p.read_text(encoding="utf-8") for p in (RAIZ / "tests").glob("test_*.py"))
    for fn in ("carregar_contexto", "verificar_traducao", "verificar_ligacao", "aplicar_decisao", "verificar_redacao", "decidir_campo"):
        assert fn in testes, f"fronteira sem caso: {fn}"


def test_hooks_bloqueiam_de_verdade():
    r = subprocess.run(["bash", ".claude/hooks/prova.sh"], cwd=RAIZ, capture_output=True, text=True, check=False)
    assert r.returncode == 0, r.stdout + r.stderr


def _conferir():
    import importlib.util

    spec = importlib.util.spec_from_file_location("conferir_instrucoes", RAIZ / "scripts" / "conferir_instrucoes.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_instrucoes_em_tres_camadas_no_modelo():
    assert _conferir().conferir(RAIZ) == []


def test_instrucoes_em_tres_camadas_no_repositorio_do_framework():
    if not (RAIZ.parent / "referencia").exists():
        pytest.skip("projeto que copiou a referência: não há repositório do framework acima")
    assert _conferir().conferir(RAIZ.parent) == []


def test_conferir_reprova_claude_md_sem_import_e_mapa_quebrado(tmp_path):
    (tmp_path / "CLAUDE.md").write_text("# regras\nleia o AGENTS.md\n", encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text("## Onde está cada coisa\n| x | `docs/nao-existe.md` |\n", encoding="utf-8")
    regras = tmp_path / ".claude" / "rules"
    regras.mkdir(parents=True)
    (regras / "sem-paths.md").write_text("# vale sempre\n" + "linha\n" * 199, encoding="utf-8")
    problemas = "\n".join(_conferir().conferir(tmp_path))
    assert "primeira linha do CLAUDE.md" in problemas
    assert "docs/nao-existe.md" in problemas
    assert "sem paths:" in problemas
    assert "limite 200" in problemas


def test_import_dentro_de_crase_nao_conta(tmp_path):
    (tmp_path / "CLAUDE.md").write_text("@AGENTS.md\nexemplo: `@docs/grande.md`\n", encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text("# regras\n", encoding="utf-8")
    assert _conferir().conferir(tmp_path) == []


def _modulo(nome: str):
    import importlib.util

    spec = importlib.util.spec_from_file_location(nome, RAIZ / "scripts" / f"{nome}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome] = mod                     # dataclass com anotações adiadas procura o módulo aqui
    spec.loader.exec_module(mod)
    return mod


def _plano(tmp_path: Path, passo: dict) -> Path:
    (tmp_path / "docs").mkdir(parents=True, exist_ok=True)
    (tmp_path / "src").mkdir(exist_ok=True)
    plano = {"passo_ativo": passo["id"], "passos": [passo], "estados_validos": ["planejado", "implementado", "validado", "autorizado"]}
    (tmp_path / "docs" / "plano-ativo.json").write_text(json.dumps(plano, ensure_ascii=False), encoding="utf-8")
    return tmp_path


PROPOSTA = {"o_que": "x", "por_que": "y", "verificado": "z", "testado": "w", "impacto": "v"}
AUTORIZO = {"texto": "autorizo", "por": "Matheus Pereira Ribeiro", "em": "2026-12-28"}


def test_t3_recusa_passo_sem_proposta_com_contexto(tmp_path):
    conferir_passo = _modulo("conferir_passo")
    raiz = _plano(tmp_path, {"id": "p1", "tipo": "construcao", "proposta": {"o_que": "x"}, "autorizacao": AUTORIZO})
    problemas = conferir_passo.conferir(raiz, [])
    assert any("proposta sem por_que" in p for p in problemas), problemas
    raiz = _plano(tmp_path, {"id": "p1", "tipo": "construcao", "proposta": PROPOSTA})
    assert any("sem o 'autorizo'" in p for p in conferir_passo.conferir(raiz, []))
    raiz = _plano(tmp_path, {"id": "p1", "tipo": "construcao", "proposta": PROPOSTA, "autorizacao": AUTORIZO})
    assert conferir_passo.conferir(raiz, []) == []


def test_t3_recusa_correcao_sem_causa_e_sem_caso(tmp_path):
    conferir_passo = _modulo("conferir_passo")
    raiz = _plano(tmp_path, {"id": "fix", "tipo": "correcao", "arquivos_permitidos": ["src/", "tests/"], "proposta": PROPOSTA, "autorizacao": AUTORIZO, "causa": {"etapa": "carregar_contexto"}})
    problemas = conferir_passo.conferir(raiz, ["src/mp_agent/conversa.py"])
    assert any("sem causa (fronteira, rastro)" in p for p in problemas), problemas
    assert any("sem caso novo ou alterado" in p for p in problemas), problemas
    raiz = _plano(tmp_path, {"id": "fix", "tipo": "correcao", "arquivos_permitidos": ["src/", "tests/"], "proposta": PROPOSTA, "autorizacao": AUTORIZO,
                             "causa": {"etapa": "carregar_contexto", "fronteira": "F3", "rastro": "trace 4c695d0c"}})
    assert conferir_passo.conferir(raiz, ["src/mp_agent/conversa.py", "tests/error_suite/cases/ERR-0047.yaml"]) == []


def test_t3_recusa_remendo_em_src(tmp_path):
    conferir_passo = _modulo("conferir_passo")
    raiz = _plano(tmp_path, {"id": "p1", "tipo": "construcao", "proposta": PROPOSTA, "autorizacao": AUTORIZO})
    (raiz / "src" / "a.py").write_text("x = 1  # FIXME depois\ntry:\n    pass\nexcept Exception:\n    pass\n", encoding="utf-8")
    (raiz / "src" / "b.py").write_text("# todo assunto aberto fica na agenda\n", encoding="utf-8")
    problemas = conferir_passo.conferir(raiz, [])
    assert any("a.py:1: marcador de remendo (FIXME)" in p for p in problemas), problemas
    assert any("a.py: erro engolido" in p for p in problemas), problemas
    assert not any("b.py" in p for p in problemas), problemas


def test_t3_no_repositorio_da_referencia_passa():
    conferir_passo = _modulo("conferir_passo")
    assert conferir_passo.conferir(RAIZ, None) == []


def test_t3_acha_remendo_em_typescript_e_na_pasta_do_plano(tmp_path):
    conferir_passo = _modulo("conferir_passo")
    raiz = _plano(tmp_path, {"id": "p1", "tipo": "construcao", "proposta": PROPOSTA, "autorizacao": AUTORIZO})
    (raiz / "src" / "a.ts").write_text("try { f() } catch (e) {\n  // depois\n}\n", encoding="utf-8")
    (raiz / "src" / "b.tsx").write_text("const x = 1 // HACK\n", encoding="utf-8")
    (raiz / "src" / "c.ts").write_text("try { f() } catch (e) { registrar(e) }\n", encoding="utf-8")
    problemas = conferir_passo.conferir(raiz, [])
    assert len(problemas) == 2 and "a.ts: erro engolido" in problemas[0] and "b.tsx:1" in problemas[1], problemas
    assert conferir_passo.conferir_remendo(raiz, ["app/"]) == []


def test_t3_recusa_arquivo_fora_do_passo_no_commit(tmp_path):
    conferir_passo = _modulo("conferir_passo")
    raiz = _plano(tmp_path, {"id": "p1", "tipo": "construcao", "arquivos_permitidos": ["src/ok/", "README.md"], "proposta": PROPOSTA, "autorizacao": AUTORIZO})

    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=raiz, check=True, capture_output=True)

    git("init")
    (raiz / "src" / "ok").mkdir()
    for nome in ("src/ok/com espaço.py", "src/fora.py", "README.md", "README.md.bak"):
        (raiz / nome).write_text("x = 1\n", encoding="utf-8")
    git("add", "-A")
    problemas = conferir_passo.conferir(raiz, conferir_passo.em_stage(raiz))
    assert sorted(p.split(" fora")[0] for p in problemas) == ["README.md.bak", "src/fora.py"], problemas


def test_t3_aceita_caso_de_arquitetura_na_correcao(tmp_path):
    conferir_passo = _modulo("conferir_passo")
    raiz = _plano(tmp_path, {"id": "fix", "tipo": "correcao", "arquivos_permitidos": ["docs/", "tests/"], "proposta": PROPOSTA, "autorizacao": AUTORIZO,
                             "causa": {"etapa": "Árvore do projeto", "fronteira": "T4", "rastro": "clone novo, pytest"}})
    assert conferir_passo.conferir(raiz, ["docs/evals/rodadas/.gitkeep", "tests/test_arquitetura.py"]) == []
    assert any("sem caso novo ou alterado" in p for p in conferir_passo.conferir(raiz, ["docs/evals/rodadas/.gitkeep"]))


def test_alcance_todo_assunto_da_ia_chega_ao_dado():
    from mp_agent.dados import conferir_alcance
    from mp_agent.exemplo import PACOTE, abrir_exemplo

    with abrir_exemplo() as con:
        assert conferir_alcance(con, PACOTE, date.today()) == []


def test_arvore_do_projeto_esta_no_padrao():
    assert _modulo("conferir_arvore").conferir(RAIZ) == []


def test_arvore_recusa_o_que_esta_fora_e_pasta_que_nao_vai_para_o_git(tmp_path):
    conferir_arvore = _modulo("conferir_arvore")

    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    for pasta in conferir_arvore.PASTAS_OBRIGATORIAS:
        (tmp_path / pasta).mkdir(parents=True)
        (tmp_path / pasta / "x.md").write_text("x\n", encoding="utf-8")
    for arquivo in conferir_arvore.ARQUIVOS_OBRIGATORIOS:
        (tmp_path / arquivo).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / arquivo).write_text(".venv/\n" if arquivo == ".gitignore" else "{}\n", encoding="utf-8")
    git("init")
    git("add", "-A")
    assert conferir_arvore.conferir(tmp_path) == []

    (tmp_path / "docs" / "evals" / "rodadas" / "x.md").unlink()          # pasta obrigatória vazia: o Git não leva
    (tmp_path / "rascunho.py").write_text("x = 1\n", encoding="utf-8")       # arquivo solto na raiz
    (tmp_path / "docs" / "quality").mkdir()                              # pasta fora do padrão em docs/
    (tmp_path / "docs" / "quality" / "x.md").write_text("x\n", encoding="utf-8")
    (tmp_path / ".venv").mkdir()                                         # ambiente local: ignorado
    git("add", "-A")
    (tmp_path / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")      # venceria o pyproject.toml, mesmo vazio
    (tmp_path / "pyproject.toml").write_text("[tool.pytest.ini_options]\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")   # deixou o ambiente virtual de fora
    git("add", "-A")
    assert conferir_arvore.conferir(tmp_path) == [
        ".gitignore: não lista .venv (o ambiente virtual não vai para o Git)",
        "docs/evals/rodadas: pasta obrigatória sem arquivo versionado (ponha um .gitkeep)",
        "docs/quality: fora da árvore do projeto",
        "pytest.ini: a configuração do pytest fica no pyproject.toml; com os dois, o pytest.ini vence e a do pyproject deixa de valer",
        "rascunho.py: fora da árvore do projeto",
    ]
    plano = {"arvore_do_projeto": ["rascunho.py", "docs/quality/"]}
    (tmp_path / "docs" / "plano-ativo.json").write_text(json.dumps(plano), encoding="utf-8")
    (tmp_path / "pytest.ini").unlink()
    (tmp_path / ".gitignore").write_text(".venv/\n__pycache__/\n", encoding="utf-8")
    git("add", "-A")
    assert conferir_arvore.conferir(tmp_path) == ["docs/evals/rodadas: pasta obrigatória sem arquivo versionado (ponha um .gitkeep)"]
    for obrigatorio in ("README.md", ".gitignore"):
        assert obrigatorio in conferir_arvore.ARQUIVOS_OBRIGATORIOS


def test_t3_registro_de_ferramenta_entra_no_commit_de_qualquer_passo(tmp_path):
    conferir_passo = _modulo("conferir_passo")
    raiz = _plano(tmp_path, {"id": "p1", "tipo": "construcao", "arquivos_permitidos": ["src/"], "proposta": PROPOSTA, "autorizacao": AUTORIZO})
    problemas = conferir_passo.conferir(raiz, ["docs/auditorias/2026-12-30-abc1234.json", "docs/evals/rodadas/2026-12-30-replay-x.json", "docs/evals/gold/lote.yaml"])
    assert problemas == ["docs/evals/gold/lote.yaml fora dos arquivos permitidos do passo p1"], problemas


def test_plano_substituido_nao_pode_ser_o_plano_que_vale(tmp_path):
    (tmp_path / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text("# regras\n", encoding="utf-8")
    planos = tmp_path / "docs" / "plans"
    planos.mkdir(parents=True)
    (planos / "2026-01-01-antigo.md").write_text("# Plano\n\n**Substituído por `2026-02-01-novo.md` em 01/02/2026.**\n", encoding="utf-8")
    (planos / "2026-02-01-novo.md").write_text("# Plano novo\n\n**Substitui:** `2026-01-01-antigo.md`.\n", encoding="utf-8")
    (planos / "2025-12-01-orfao.md").write_text("# Plano\n\n**Substituído por `nao-existe.md`.**\n", encoding="utf-8")
    ativo = tmp_path / "docs" / "plano-ativo.json"
    ativo.write_text(json.dumps({"plano": "docs/plans/2026-01-01-antigo.md"}), encoding="utf-8")
    problemas = _conferir().conferir_planos(tmp_path)
    assert problemas == [
        "docs/plans/2025-12-01-orfao.md diz que foi substituído por nao-existe.md, que não existe em docs/plans/",
        "o plano-ativo.json cita docs/plans/2026-01-01-antigo.md, que foi substituído por 2026-02-01-novo.md",
    ]
    assert _conferir().plano_que_vale(tmp_path) == ("docs/plans/2026-01-01-antigo.md", None, "2026-02-01-novo.md")
    ativo.write_text(json.dumps({"plano": "docs/plans/2026-02-01-novo.md"}), encoding="utf-8")
    (planos / "2025-12-01-orfao.md").unlink()
    assert _conferir().conferir_planos(tmp_path) == []
    assert _conferir().plano_que_vale(tmp_path) == ("docs/plans/2026-02-01-novo.md", "2026-01-01-antigo.md", None)


def test_framework_dentro_do_projeto_com_versao(tmp_path):
    conferir = _conferir()
    trazer = _modulo("trazer_framework")
    projeto, origem = tmp_path / "projeto", tmp_path / "MP-AI"
    (projeto / "docs").mkdir(parents=True)
    (projeto / "docs" / "plano-ativo.json").write_text("{}", encoding="utf-8")
    assert conferir.conferir_framework(projeto) == ["docs/framework/ não existe: todo projeto traz o framework em partes (python scripts/trazer_framework.py <pasta do MP-AI>)"]
    (projeto / "docs" / "framework").mkdir()
    (projeto / "docs" / "framework" / "04-interpretar.md").write_text("# Interpretar\n", encoding="utf-8")
    assert conferir.conferir_framework(projeto) == ["docs/framework/VERSAO não existe ou não traz o commit do MP-AI de origem"]

    (origem / "docs" / "partes").mkdir(parents=True)
    (origem / "docs" / "partes" / "00-inicio.md").write_text("# Início\n", encoding="utf-8")
    (origem / "docs" / "partes" / "05-investigar.md").write_text("# Investigar\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=origem, check=True)
    subprocess.run(["git", "add", "-A"], cwd=origem, check=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base"], cwd=origem, check=True)
    assert trazer.trazer(origem, projeto) == ["00-inicio.md", "05-investigar.md"]
    assert not (projeto / "docs" / "framework" / "04-interpretar.md").exists()      # a cópia é inteira: parte antiga sai
    assert conferir.conferir_framework(projeto) == []
    assert conferir.conferir_framework(RAIZ) == []                                # a referência mora dentro do repositório do framework


def test_modelo_de_dados_tem_as_restricoes():
    from mp_agent.dados import conferir_restricoes
    from mp_agent.exemplo import abrir_exemplo

    with abrir_exemplo() as con:
        assert conferir_restricoes(con) == []


def test_auditoria_confere_bibliotecas_instaladas():
    auditar = _modulo("auditar")
    instaladas = {"pytest": "8.3.4", "ruff": "0.16.9"}
    assert auditar.conferir_instalado("pytest==8.3.4\nruff==0.16.9\n", instaladas.get) == []
    assert auditar.conferir_instalado("pytest==8.3.4\n# nota\nbandit==1.8.3\nruff==0.17.0\nyaml>=6\n", instaladas.get) == [
        "bandit: não instalada (requirements.txt pede 1.8.3)",
        "ruff: instalada 0.16.9, requirements.txt pede 0.17.0",
        "yaml>=6: sem versão fixa (use ==)",
    ]


def test_auditoria_so_vale_para_o_commit_auditado(tmp_path):
    auditar = _modulo("auditar")

    def git(*args: str) -> str:
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=tmp_path, check=True, capture_output=True, text=True).stdout.strip()

    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "plano-ativo.json").write_text(json.dumps({"sempre_editaveis": ["docs/historico.md"]}), encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
    git("init", "-b", "main")
    git("add", "-A")
    git("commit", "-m", "base")
    assert auditar.conferir_registro(tmp_path) == ["nenhuma auditoria aprovada para o commit que vai subir; rode python scripts/auditar.py"]

    itens = [auditar.Item("pytest", True, "ok")]
    destino = auditar.gravar(tmp_path, itens)
    assert destino.parent == tmp_path / "docs" / "auditorias" and json.loads(destino.read_text(encoding="utf-8"))["aprovado"] is True
    (tmp_path / "docs" / "historico.md").write_text("feito\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-m", "registros")
    assert auditar.conferir_registro(tmp_path) == []                     # depois da auditoria só mudaram registros

    (tmp_path / "src" / "a.py").write_text("x = 2\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-m", "codigo")
    assert auditar.conferir_registro(tmp_path) == ["nenhuma auditoria aprovada para o commit que vai subir; rode python scripts/auditar.py"]
    with pytest.raises(ValueError, match="item vermelho"):
        auditar.gravar(tmp_path, [auditar.Item("ruff", False, "E501")])


def test_hooks_cobrem_terminal_mcp_e_falha():
    pre = json.loads((RAIZ / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
    escreve = next(g for g in pre if "mcp__" in g["matcher"])
    for nome in ("Edit", "Write", "NotebookEdit", "Bash", "PowerShell", "Monitor", "mcp__n8n__update_workflow"):
        assert re.search(escreve["matcher"], nome), nome
    assert not re.search(escreve["matcher"], "TodoWrite")
    for grupo in pre:
        for hook in grupo["hooks"]:
            assert "$CLAUDE_PROJECT_DIR" in hook["command"] and hook["onFailure"] == "block"
