"""Roda todos os casos da suíte de erros. Um arquivo YAML = um teste.

Registrar um bug novo é criar um arquivo em `cases/`, não escrever código de teste.
Nada é publicado sem esta suíte inteira passar. O caso traz a tradução (saída real do
extrator) e, se houver, os apontamentos do modelo; o resto é o núcleo, sem modelo.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from mp_agent import (
    Apontamento,
    Assunto,
    Conversa,
    Fato,
    Pacote,
    Ponta,
    TipoAssunto,
    Trecho,
    enviar_fora_do_turno,
    turno,
)

CASES_DIR = Path(__file__).parent / "cases"

# Pacote fictício da suíte: uma clínica genérica com agendamento, cancelamento e preços.
PACOTE = Pacote(
    tipos={
        "agendar": TipoAssunto("agendar", ("agendar", "marcar"), "ia", acao="executar", campos=("servico", "data", "periodo")),
        "cancelar": TipoAssunto("cancelar", ("cancelar", "cancela"), "ia", acao="executar", campos=()),
        "preco_limpeza": TipoAssunto("preco_limpeza", ("limpeza",), "ia", atributos=("preco",)),
        "aparelho": TipoAssunto("aparelho", ("aparelho",), "ia", atributos=("preco", "manutencao")),
        "spa": TipoAssunto("spa", ("spa",), "ia", atributos=("como_funciona", "massagem", "banho", "sauna", "esfoliacao")),
        "consulta": TipoAssunto("consulta", ("consulta",), "ia", atributos=("preco",)),
        "horario": TipoAssunto("horario", ("horário", "horario"), "ia", atributos=("funcionamento",)),
        "convenio": TipoAssunto("convenio", ("convênio", "convenio"), "equipe", acao="transferir"),
    },
    chaves={"adulto": ("adulto",), "infantil": ("infantil", "criança"), "centro": ("centro",), "shopping": ("shopping",)},
    parsers={
        "servico": re.compile(r"\b(limpeza|clareamento|avaliacao|avaliação)\b", re.IGNORECASE),
        "data": re.compile(r"\b(segunda|terça|terca|quarta|quinta|sexta|sábado|sabado|domingo|\d{1,2}/\d{1,2})\b", re.IGNORECASE),
        "periodo": re.compile(r"\b(manhã|manha|tarde|noite)\b", re.IGNORECASE),
    },
    formas_conferidas={
        "check_de_fechamento": {"nada_mais": ("não", "nao", "só isso", "obrigado"), "faltou_algo": ("faltou",)},
        "confirmacao_acao": {"aceitou": ("sim", "pode", "confirma", "isso"), "recusou": ("não", "nao")},
        "confirmacao_transferencia": {"aceitou": ("sim", "sim, por favor", "pode", "ok"), "recusou": ("não", "nao")},
    },
)
FATOS = {
    "preco_limpeza": [Fato("f12", "preco", "<preço da limpeza>", "tabela#1")],
    "aparelho": [Fato("f20", "manutencao", "<manutenção do aparelho>", "tabela#2")],   # a base tem a manutenção, não o preço
    "spa": [                                                                             # assunto grande: três itens em destaque, definidos com o cliente
        Fato("f30", "massagem", "<massagem>", "tabela#3", destaque=2),
        Fato("f31", "banho", "<banho>", "tabela#3", destaque=3),
        Fato("f32", "sauna", "<sauna>", "tabela#3"),
        Fato("f33", "esfoliacao", "<esfoliação>", "tabela#3"),
        Fato("f34", "como_funciona", "<como funciona o spa>", "tabela#3", destaque=1),
    ],
    "consulta": [                                                                        # a resposta muda conforme o contexto
        Fato("f60", "preco", "<preço da consulta de adulto>", "tabela#4", contexto="adulto"),
        Fato("f61", "preco", "<preço da consulta infantil>", "tabela#4", contexto="infantil"),
    ],
    "horario": [                                                                         # a resposta muda conforme o dono do fato
        Fato("f70", "funcionamento", "<horário da unidade Centro>", "tabela#5", dono="centro"),
        Fato("f71", "funcionamento", "<horário da unidade Shopping>", "tabela#5", dono="shopping"),
    ],
}


def fonte(tipo: str, chaves: dict[str, str]) -> list[Fato]:
    return list(FATOS.get(tipo, []))


def load_cases() -> list[dict]:
    return [yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(CASES_DIR.glob("*.yaml"))]


def montar(antes: dict) -> Conversa:
    c = Conversa("suite")
    for a in antes.get("assuntos", []):
        assunto = Assunto(a["id"], a.get("tipo"), [a.get("trecho", "")], a.get("situacao", "aberto"), chaves=dict(a.get("chaves", {})), fatos_ditos=list(a.get("fatos_ditos", [])), repeticoes=dict(a.get("repeticoes", {})))
        tipo = PACOTE.tipos.get(a.get("tipo") or "")
        if tipo and tipo.acao in ("coletar", "executar"):
            assunto.pontas = [Ponta(f"P{i + 1}", campo) for i, campo in enumerate(tipo.campos)]
            for campo, valor in a.get("campos", {}).items():
                p = next(p for p in assunto.pontas if p.atributo == campo)
                p.valor, p.situacao = valor, "respondida"
        c.assuntos.append(assunto)
    c.assunto_ativo = antes.get("ativo")
    c.esclarecimentos_seguidos = antes.get("esclarecimentos_seguidos", 0)
    if antes.get("enviado"):
        pergunta = PACOTE.perguntas[antes["pergunta"]] if antes.get("pergunta") else None
        sobre = antes.get("assunto") or antes.get("ativo") or (c.assuntos[-1].id if c.assuntos else None)
        enviar_fora_do_turno(c, antes["enviado"], "agente", pergunta, sobre)
        if c.expectativa and antes.get("campo"):
            c.expectativa.campo = antes["campo"]
    return c


@pytest.mark.parametrize("case", load_cases(), ids=lambda c: c["id"])
def test_case(case: dict) -> None:
    c = montar(case.get("antes", {}) or {})
    exp_id = c.expectativa.id if c.expectativa else None
    apontamentos = [Apontamento(a["trecho"], exp_id if a.get("alvo") == "E" else a.get("alvo"), a.get("resposta")) for a in case.get("apontamentos", [])]
    reg = turno(c, case["mensagem"], [Trecho(**t) for t in case["traducao"]], PACOTE, fonte, apontamentos=apontamentos)
    esperado = case["esperado"]
    assert reg.orientacao["movimento"] == esperado["movimento"], f"{case['id']}: {case['title']}\n{reg.orientacao}"
    assert reg.orientacao["movimento"] not in esperado.get("nao", []), case["id"]
    for assunto_id, situacao in esperado.get("estado", {}).items():
        assert c.assunto(assunto_id).situacao == situacao, case["id"]
    if "dados" in esperado:
        assert reg.orientacao["dados"] == esperado["dados"] or {p.atributo: p.valor for p in c.assunto(reg.orientacao["assunto"] or esperado.get("assunto", "A1")).pontas if p.valor} == esperado["dados"], case["id"]
    for chave in ("fatos", "falta", "repetida", "opcoes"):
        if chave in esperado:
            assert reg.orientacao[chave] == esperado[chave], f"{case['id']}: {chave}\n{reg.orientacao}"
    if "lacunas" in esperado:
        assert [lac["motivo"] for lac in reg.lacunas] == esperado["lacunas"], case["id"]
    if "campo" in esperado:
        assert reg.orientacao["campo"] == esperado["campo"], case["id"]
    if "reprova" in esperado:
        assert any(esperado["reprova"] in p for p in reg.verificacao_traducao + reg.verificacao_ligacao), case["id"]
