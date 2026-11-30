"""Controle do turno: responder ao que foi perguntado, e só a isso.

Implementa, sem LLM, três peças da seção "Controle do turno" do framework:

- plano de resposta: um item por pedido do cliente, com a política do não sei;
- verificador de pertinência (camada de código): cada item coberto, nada fora do plano,
  nada repetido sem pedido;
- turno obsoleto e um escritor só: a resposta só sai se nada mudou desde o início do turno.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Conduct = Literal["responder", "esclarecer", "nao_sei", "fora_do_escopo", "transferir", "encerrar"]
RequestKind = Literal["pergunta", "pedido", "informacao", "reclamacao", "cumprimento", "agradecimento"]


@dataclass
class Request:
    """Um pedido do cliente no turno (campo `pedidos` do extrator, já validado)."""

    id: str
    kind: RequestKind
    about: str
    retakes: str | None = None  # id de um pedido anterior que o cliente repete


@dataclass
class DialogRecord:
    """O que já foi dito. Escrito pelo código, nunca pelo modelo."""

    answered: dict[str, list[str]] = field(default_factory=dict)  # pedido -> fatos usados
    facts_said: set[str] = field(default_factory=set)
    open_requests: list[Request] = field(default_factory=list)


@dataclass
class PlanItem:
    request_id: str
    conduct: Conduct
    facts: list[str] = field(default_factory=list)
    gap: str | None = None


@dataclass
class Plan:
    items: list[PlanItem]
    do_not_repeat: set[str]


def build_plan(
    requests: list[Request],
    record: DialogRecord,
    facts_by_topic: dict[str, list[str]],
    in_scope: set[str],
    missing_field: dict[str, str] | None = None,
) -> Plan:
    """Um item por pedido, na ordem: pedidos do turno, depois pedidos abertos antigos.

    facts_by_topic: fatos autorizados que o Investigar encontrou, por assunto.
    in_scope: assuntos do negócio do cliente (o resto é fora do escopo).
    missing_field: assunto -> campo que falta para responder (vira esclarecer).
    """
    missing_field = missing_field or {}
    items: list[PlanItem] = []
    clarifying = False
    pending = list(requests) + [r for r in record.open_requests if r.id not in {q.id for q in requests}]
    for req in pending:
        if req.kind in ("cumprimento", "agradecimento"):
            items.append(PlanItem(req.id, "encerrar" if req.kind == "agradecimento" else "responder"))
            continue
        if req.kind == "informacao":
            continue  # só muda o estado; não vira conteúdo na resposta
        if req.about not in in_scope:
            items.append(PlanItem(req.id, "fora_do_escopo"))
            continue
        if req.about in missing_field and not clarifying:
            items.append(PlanItem(req.id, "esclarecer", gap=missing_field[req.about]))
            clarifying = True  # no máximo uma pergunta por turno
            continue
        facts = facts_by_topic.get(req.about, [])
        if not facts:
            items.append(PlanItem(req.id, "nao_sei"))
            continue
        if req.retakes and req.retakes in record.answered:
            new = [f for f in facts if f not in record.answered[req.retakes]]
            # repetir a mesma resposta é proibido: outro fato, ou transferir
            items.append(PlanItem(req.id, "responder", facts=new) if new else PlanItem(req.id, "transferir"))
            continue
        items.append(PlanItem(req.id, "responder", facts=facts))
    return Plan(items=items, do_not_repeat=set(record.facts_said))


def check_relevance(plan: Plan, facts_in_text: set[str]) -> list[str]:
    """Camada de código do verificador de pertinência. Devolve os motivos de reprovação.

    facts_in_text: ids de fatos que o texto do redator usou (marcados pelo redator e
    conferidos pelo verificador de fatos).
    """
    problems: list[str] = []
    planned = {f for item in plan.items for f in item.facts}
    for item in plan.items:
        if item.conduct == "responder" and item.facts and not set(item.facts) & facts_in_text:
            problems.append(f"pedido {item.request_id} sem resposta")
    extra = facts_in_text - planned
    if extra:
        problems.append(f"fora do plano: {sorted(extra)}")
    repeated = (facts_in_text & plan.do_not_repeat) - planned
    if repeated:
        problems.append(f"repetiu sem pedido: {sorted(repeated)}")
    return problems


SendDecision = Literal["enviar", "refazer", "descartar"]


def before_send(turn_last_message_id: str, current_last_message_id: str, human_active: bool) -> SendDecision:
    """Turno obsoleto e um escritor só, na Saída."""
    if human_active:
        return "descartar"
    if turn_last_message_id != current_last_message_id:
        return "refazer"
    return "enviar"
