"""T4 — testes de arquitetura: o código não pode divergir do desenho do framework."""
import json
import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_extrator_nao_tem_campo_de_decisao():
    from mp_agent.turn_control import ExtractionProposal

    campos = set(ExtractionProposal.__dataclass_fields__)
    proibidos = {"posicao", "position", "proximo_passo", "next_step", "resposta", "transferir", "transfer", "movimento", "conduta", "confianca"}
    assert not (campos & proibidos), f"o extrator ganhou atribuição de decisão: {campos & proibidos}"


def test_limiares_vem_do_arquivo_nao_do_codigo():
    fonte = (RAIZ / "src" / "mp_agent" / "faixas.py").read_text(encoding="utf-8")
    assert not re.search(r"a_favor\s*=\s*0\.\d", fonte), "limiar fixo no código; deve vir de config/faixas.yaml"
    assert (RAIZ / "config" / "faixas.yaml").exists()


def test_plano_ativo_tem_passo_arquivos_criterio_e_estado():
    plano = json.loads((RAIZ / "docs" / "plano-ativo.json").read_text(encoding="utf-8"))
    ativo = next(p for p in plano["passos"] if p["id"] == plano["passo_ativo"])
    assert ativo["arquivos_permitidos"] and ativo["criterio"]
    assert ativo["estado"] in plano["estados_validos"]


def test_toda_fronteira_tem_caso():
    # F3, F4 (verify_envelope / verify_extraction), F5 (apply_event), F7/F8 (Guidance / verify), F9 (before_send)
    testes = "\n".join(p.read_text(encoding="utf-8") for p in (RAIZ / "tests").glob("test_*.py"))
    for fn in ("verify_envelope", "verify_extraction", "apply_event", "verify_guidance", "before_send", "decidir_campo"):
        assert fn in testes, f"fronteira sem caso: {fn}"


def test_hooks_bloqueiam_de_verdade():
    r = subprocess.run(["bash", ".claude/hooks/prova.sh"], cwd=RAIZ, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_claude_md_do_projeto_tem_ate_200_linhas():
    claude_md = RAIZ.parent / "CLAUDE.md"
    assert len(claude_md.read_text(encoding="utf-8").splitlines()) <= 200
