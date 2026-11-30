"""Máquina de estados da conversa: o código é dono da posição.

O extrator é um tradutor e não decide nada. Este módulo implementa, sem LLM, o que fica
em volta dele na seção "Máquina de estados da conversa" do framework:

- caminho determinístico: o que é previsível é resolvido por regra, antes do extrator;
- tabela de transições: o evento proposto só é aceito se for permitido na posição atual;
- tabela de respostas por intenção: sei ou não sei é uma consulta;
- verificador: a resposta só usa os fatos da entrada da tabela;
- turno obsoleto e um escritor só: a resposta só sai se nada mudou desde o início do turno.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

# --------------------------------------------------------------------------- estado


@dataclass
class OpenQuestion:
    id: str
    kind: Literal["sim_nao", "opcoes"]
    about: str
    options: list[str] = field(default_factory=list)


@dataclass
class ConversationState:
    position: str
    open_question: OpenQuestion | None = None
    last_answer: tuple[str, frozenset[str]] | None = None  # (intenção, fatos usados)
    human_active: bool = False


# Posição -> {evento: próxima posição}. Evento fora da tabela é recusado.
# "perguntou" mantém a posição: a pergunta é respondida e a pendência continua aberta.
Transitions = dict[str, dict[str, str]]

ANY = "*"


def apply_event(state: ConversationState, event: str, transitions: Transitions) -> bool:
    """Aplica o evento se a transição for permitida. Devolve se foi aceito."""
    allowed = {**transitions.get(ANY, {}), **transitions.get(state.position, {})}
    if event not in allowed:
        return False  # posição não muda; a Decisão esclarece ou repara
    state.position = allowed[event]
    return True


# --------------------------------------------------------------------------- caminho determinístico

YES = {"sim", "s", "pode ser", "pode", "ok", "isso", "confirmo", "certo", "claro"}
NO = {"não", "nao", "n", "não pode", "nao pode", "negativo"}
ORDINALS = {"primeira": 1, "primeiro": 1, "segunda": 2, "segundo": 2, "terceira": 3, "terceiro": 3}


def _norm(text: str) -> str:
    return re.sub(r"[!.,?]+$", "", text.strip().lower())


def resolve_deterministic(text: str, state: ConversationState) -> str | None:
    """Tenta resolver sem LLM. Devolve o evento, ou None para chamar o extrator."""
    q = state.open_question
    t = _norm(text)
    if q and q.kind == "sim_nao":
        if t in YES:
            return "confirmou"
        if t in NO:
            return "negou"
    if q and q.kind == "opcoes":
        if t.isdigit() and 1 <= int(t) <= len(q.options):
            return f"escolheu:{q.options[int(t) - 1]}"
        for word, n in ORDINALS.items():
            if word in t.split() and n <= len(q.options):
                return f"escolheu:{q.options[n - 1]}"
        for opt in q.options:
            if t == opt.lower():
                return f"escolheu:{opt}"
    return None


# --------------------------------------------------------------------------- sei ou não sei

Conduct = Literal["responder", "nao_sei", "fora_do_escopo", "transferir"]


@dataclass
class Answer:
    conduct: Conduct
    intent: str | None = None
    facts: frozenset[str] = frozenset()


def lookup_answer(
    intent: str | None,
    answers: dict[str, list[str]],
    in_scope: set[str],
    state: ConversationState,
) -> Answer:
    """Consulta a tabela de respostas por intenção. Nenhum julgamento de modelo aqui."""
    if intent is None:  # extrator devolveu fora_da_lista
        return Answer("nao_sei")
    if intent not in in_scope:
        return Answer("fora_do_escopo", intent)
    facts = answers.get(intent)
    if not facts:
        return Answer("nao_sei", intent)
    if state.last_answer and state.last_answer[0] == intent:
        new = frozenset(facts) - state.last_answer[1]
        # mesma intenção já respondida: não repete; usa outro fato ou transfere
        return Answer("responder", intent, new) if new else Answer("transferir", intent)
    return Answer("responder", intent, frozenset(facts))


# --------------------------------------------------------------------------- verificador


def verify(answer: Answer, facts_in_text: set[str], action_facts: set[str] | None = None) -> list[str]:
    """Camada de código do verificador. Devolve os motivos de reprovação."""
    problems: list[str] = []
    allowed = set(answer.facts) | (action_facts or set())
    extra = facts_in_text - allowed
    if extra:
        problems.append(f"fato fora da entrada: {sorted(extra)}")
    if answer.conduct == "responder" and answer.facts and not (facts_in_text & answer.facts):
        problems.append("a resposta não usa nenhum fato da entrada")
    return problems


# --------------------------------------------------------------------------- saída

SendDecision = Literal["enviar", "refazer", "descartar"]


def before_send(turn_last_message_id: str, current_last_message_id: str, state: ConversationState) -> SendDecision:
    """Turno obsoleto e um escritor só."""
    if state.human_active or state.position == "transferida":
        return "descartar"
    if turn_last_message_id != current_last_message_id:
        return "refazer"
    return "enviar"
