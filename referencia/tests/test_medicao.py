"""Estrutura da Fase 5: medição da tradução e replay, sem modelo (decisão de 28/12/2026)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

from mp_agent import (
    Fato,
    ItemGold,
    Pacote,
    TipoAssunto,
    Trecho,
    TurnoRegistrado,
    comparar_traducao,
    medir,
    replay,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import medir_traducao
import replay as replay_cli

PACOTE = Pacote(
    tipos={
        "agendar": TipoAssunto("agendar", ("agendar", "marcar"), "ia", acao="executar", campos=("servico", "data")),
        "preco_limpeza": TipoAssunto("preco_limpeza", ("limpeza",), "ia", atributos=("preco",)),
    },
    parsers={"servico": re.compile(r"\b(limpeza|clareamento)\b", re.IGNORECASE), "data": re.compile(r"\b(segunda|terça|sexta)\b", re.IGNORECASE)},
    formas_conferidas={"confirmacao_acao": {"aceitou": ("sim", "pode"), "recusou": ("não", "nao")},
                       "check_de_fechamento": {"nada_mais": ("não", "nao", "só isso"), "faltou_algo": ("faltou",)}},
)


def fonte(tipo: str, chaves: dict[str, str]) -> list[Fato]:
    return [Fato("f1", "preco", "<preço>", "tabela#1")] if tipo == "preco_limpeza" else []


ITENS = [
    ItemGold("G-1", "quanto custa a limpeza?", [Trecho("i1", "quanto custa a limpeza?", "pergunta", ["limpeza"])]),
    ItemGold("G-2", "quero marcar clareamento na sexta", [Trecho("i1", "quero marcar clareamento na sexta", "pedido", ["clareamento", "sexta"])]),
]


def test_comparacao_conta_trechos_mencoes_e_sobras():
    obtida = [Trecho("x", "Quanto custa a LIMPEZA?", "pergunta", ["Limpeza"]), Trecho("y", "oi", "outro")]
    c = comparar_traducao(ITENS[0], obtida)
    assert (c.trechos_certos, c.trechos_esperados, c.trechos_a_mais, c.mencoes_certas) == (1, 1, 1, 1)
    assert not c.exata


def test_medir_modo_de_prova_e_instabilidade():
    esperado = {i.mensagem: i.traducao_esperada for i in ITENS}
    r = medir(ITENS, lambda m, u, e: esperado[m], passagens=3, modelo="prova")
    assert (r.acerto_exato, r.acerto_trechos, r.estabilidade) == (1.0, 1.0, 1.0)
    vezes: dict[str, int] = {}

    def instavel(m, u, e):           # erra o ato de G-2 uma vez em três; G-1 sai sempre certo
        vezes[m] = vezes.get(m, 0) + 1
        return esperado[m] if m != ITENS[1].mensagem or vezes[m] % 3 else [Trecho("i1", m, "pergunta")]

    r = medir(ITENS, instavel, passagens=3, modelo="instavel")
    assert r.acerto_exato == 0.5 and r.estabilidade == 0.5
    assert "instavel" in r.resumo()


def test_replay_aponta_so_a_divergencia():
    regs = [
        TurnoRegistrado("c1", "quanto custa a limpeza?", traducao=[Trecho("i1", "quanto custa a limpeza?", "pergunta", ["limpeza"])], movimento="answer"),
        TurnoRegistrado("c1", "quero marcar clareamento na sexta", traducao=[Trecho("i1", "quero marcar clareamento na sexta", "pedido", ["clareamento", "sexta"])], movimento="transfer"),
    ]
    divergencias, turnos = replay(regs, PACOTE, fonte)
    assert turnos == 2 and [d.turno for d in divergencias] == [2]
    assert divergencias[0].antes == "transfer" and divergencias[0].agora != "transfer"


def test_scripts_leem_os_formatos(tmp_path: Path):
    gold = tmp_path / "gold"
    gold.mkdir()
    (gold / "lote.yaml").write_text(yaml.safe_dump([
        {"id": "G-1", "mensagem": "quanto custa a limpeza?", "traducao_esperada": [{"id": "i1", "texto": "quanto custa a limpeza?", "ato": "pergunta", "mencoes": ["limpeza"]}], "ligacao_esperada": {"i1": "preco_limpeza"}},
    ], allow_unicode=True), encoding="utf-8")
    assert medir_traducao.main([str(gold), "--passagens", "2", "--saida", str(tmp_path / "rodadas")]) == 0
    assert list((tmp_path / "rodadas").glob("*-prova.json"))

    arq = tmp_path / "reg.jsonl"
    arq.write_text("\n".join(json.dumps(linha, ensure_ascii=False) for linha in [
        {"conversa": "c1", "mensagem": "quanto custa a limpeza?", "traducao": [{"id": "i1", "texto": "quanto custa a limpeza?", "ato": "pergunta", "mencoes": ["limpeza"]}], "movimento": "answer"},
        {"conversa": "c1", "autor": "agente", "mensagem": "Algo mais?", "pergunta": "check_de_fechamento"},
        {"conversa": "c1", "mensagem": "não", "traducao": [{"id": "i1", "texto": "não", "ato": "negacao"}], "apontamentos": [], "movimento": "close"},
    ]), encoding="utf-8")
    regs = replay_cli.carregar_registros(arq)
    assert [r.autor for r in regs] == ["cliente", "agente", "cliente"]
    divergencias, turnos = replay(regs, PACOTE, fonte)
    assert turnos == 2 and divergencias == []


def test_rodada_de_replay_registra_e_reprova_caso_pulado(tmp_path: Path):
    linhas = [
        {"conversa": "c1", "mensagem": "quanto custa a limpeza?", "traducao": [{"id": "i1", "texto": "quanto custa a limpeza?", "ato": "pergunta", "mencoes": ["limpeza"]}], "movimento": "answer"},
        {"conversa": "c1", "autor": "agente", "mensagem": "Algo mais?", "pergunta": "check_de_fechamento"},
        {"conversa": "c1", "mensagem": "não", "traducao": [{"id": "i1", "texto": "não", "ato": "negacao"}], "movimento": "close"},
    ]
    arq = tmp_path / "reg.jsonl"
    arq.write_text("\n".join(json.dumps(linha, ensure_ascii=False) for linha in linhas), encoding="utf-8")
    saida = tmp_path / "rodadas"
    assert replay_cli.main([str(arq), "--pacote", "test_medicao:PACOTE", "--fonte", "test_medicao:fonte", "--saida", str(saida), "--nome", "cliente-x"]) == 0
    (registro,) = saida.glob("*-replay-cliente-x.json")
    r = json.loads(registro.read_text(encoding="utf-8"))
    assert (r["tipo"], r["lidos"], r["rodados"], r["pulados"], r["divergencias"], r["aprovado"]) == ("replay", 3, 2, [], [], True)
    assert r["base"]["arquivo"] == "reg.jsonl" and len(r["base"]["sha256"]) == 64 and r["commit"]

    linhas[2].pop("movimento")                       # turno de cliente sem o movimento da época: não dá para comparar
    arq.write_text("\n".join(json.dumps(linha, ensure_ascii=False) for linha in linhas), encoding="utf-8")
    assert replay_cli.main([str(arq), "--pacote", "test_medicao:PACOTE", "--fonte", "test_medicao:fonte", "--saida", str(saida), "--nome", "cliente-y"]) == 1
    (registro,) = saida.glob("*-replay-cliente-y.json")
    r = json.loads(registro.read_text(encoding="utf-8"))
    assert r["rodados"] == 1 and r["aprovado"] is False
    assert r["pulados"] == [{"conversa": "c1", "turno": 2, "motivo": "sem o movimento registrado na época"}]


def test_rodada_de_medicao_diz_commit_e_base(tmp_path: Path):
    gold = tmp_path / "gold"
    gold.mkdir()
    (gold / "lote.yaml").write_text(yaml.safe_dump([
        {"id": "G-1", "mensagem": "quanto custa a limpeza?", "traducao_esperada": [{"id": "i1", "texto": "quanto custa a limpeza?", "ato": "pergunta", "mencoes": ["limpeza"]}]},
    ], allow_unicode=True), encoding="utf-8")
    assert medir_traducao.main([str(gold), "--passagens", "2", "--saida", str(tmp_path / "rodadas")]) == 0
    (registro,) = (tmp_path / "rodadas").glob("*-prova.json")
    r = json.loads(registro.read_text(encoding="utf-8"))
    assert (r["tipo"], r["lidos"], r["rodados"], r["pulados"]) == ("traducao", 1, 1, [])
    assert r["base"]["arquivo"] == "gold" and len(r["base"]["sha256"]) == 64 and r["commit"]
