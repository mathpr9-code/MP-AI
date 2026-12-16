"""Máquina de estados da conversa: o código é dono da posição.

O extrator é um tradutor e não decide nada. Este módulo implementa, sem LLM, o que fica
em volta dele na seção "Máquina de estados da conversa" do framework:

- caminho determinístico: o que é previsível é resolvido por regra, antes do extrator;
- tabela de transições: o evento proposto só é aceito se for permitido na posição atual;
- tabela de respostas por intenção: sei ou não sei é uma consulta;
- verificador: a resposta só usa os fatos da entrada da tabela;
- turno obsoleto e um escritor só: a resposta só sai se nada mudou desde o início do turno;
- fronteiras F3 e F4 ("Fronteiras de verificação"): o envelope é verificado antes de chamar
  o extrator, e a saída do extrator é verificada contra a mensagem atual, o catálogo e a
  posição antes de virar evento proposto.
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


# --------------------------------------------------------------------------- leitura do momento
# Seção "Hospitalidade conversacional" do framework: o extrator lê o momento com evidência
# literal; o código soma os sinais, escolhe o ajuste e o entrega ao redator. O momento não
# muda posição nem transfere.

AJUSTES: dict[str, str] = {
    "neutro": "o piso, na voz do cliente",
    "pressa": "só o fato, numa mensagem; sem saudação longa, sem oferta, sem pergunta extra",
    "duvida": "primeiro o que decide a escolha; opções em tópicos curtos; uma pergunta para ajudar a escolher",
    "irritacao": "reconhece sem se defender e diz o que acontece agora; sem floreio, entusiasmo nem tom triste; menos persona",
    "celebracao": "reconhece a ocasião uma vez, numa frase; registra; o que depende da equipe vai sem promessa",
    "satisfacao": "fecho de uma linha; não reabre assunto",
    "delicado": "empatia curta, sem drama, e o fato",
}
MOMENTOS = frozenset(AJUSTES)


def ler_momento(proposto: str, *, caixa_alta: bool = False, repeticao: bool = False) -> str:
    """Soma a leitura do extrator aos sinais em código (regra 14).

    ``caixa_alta`` e ``repeticao`` (segunda menção ao mesmo assunto, vinda do estado) são
    sinais de irritação. Sinal presente e leitura diferente é faixa ambígua: vale o caminho
    seguro, que é tratar como irritação (menos persona, mais solução).
    """
    if proposto not in MOMENTOS:
        proposto = "neutro"
    if (caixa_alta or repeticao) and proposto != "irritacao":
        return "irritacao"
    return proposto


# --------------------------------------------------------------------------- orientação ao redator


@dataclass
class Guidance:
    """O que a Decisão entrega ao redator: conteúdo, nunca frase.

    O redator compõe a resposta a partir destes campos; o verificador confere
    que todo fato do texto veio de ``resposta_base`` ou da confirmação da ação.
    """

    movimento: str
    momento: str = "neutro"                                    # leitura do momento, já decidida pelo código
    ajuste: str = ""                                            # como a resposta muda neste momento
    aconteceu: dict[str, str] = field(default_factory=dict)
    precisa: dict[str, str] = field(default_factory=dict)
    opcoes: list[dict[str, str]] = field(default_factory=list)
    resposta_base: list[dict[str, str]] = field(default_factory=list)
    pendencia: OpenQuestion | None = None

    def allowed_facts(self) -> set[str]:
        return {f["fato_id"] for f in self.resposta_base}


def build_guidance(
    answer: Answer,
    state: ConversationState,
    *,
    happened: dict[str, str] | None = None,
    needs: dict[str, str] | None = None,
    options: list[dict[str, str]] | None = None,
    momento: str = "neutro",
) -> Guidance:
    """Monta a orientação a partir da resposta da tabela e do estado.

    ``resposta_base`` leva só os fatos da entrada escolhida; o texto de cada
    fato é conteúdo e exemplo de como dizê-lo, não a frase a copiar.
    """
    movimento = {"responder": "answer", "nao_sei": "dont_know", "fora_do_escopo": "refuse", "transferir": "transfer"}[answer.conduct]
    base = [{"fato_id": f, "origem": f"respostas.yaml:{answer.intent}"} for f in sorted(answer.facts)]
    if momento not in MOMENTOS:
        momento = "neutro"
    return Guidance(
        movimento=movimento,
        momento=momento,
        ajuste=AJUSTES[momento],
        aconteceu=dict(happened or {}),
        precisa=dict(needs or {}),
        opcoes=list(options or []),
        resposta_base=base,
        pendencia=state.open_question,
    )


def verify_guidance(guidance: Guidance, facts_in_text: set[str], action_facts: set[str] | None = None) -> list[str]:
    """Mesma regra de verify(), sobre a orientação: fato só da resposta base ou da ação."""
    problems: list[str] = []
    allowed = guidance.allowed_facts() | (action_facts or set())
    extra = facts_in_text - allowed
    if extra:
        problems.append(f"fato fora da orientação: {sorted(extra)}")
    if guidance.movimento == "answer" and guidance.resposta_base and not (facts_in_text & guidance.allowed_facts()):
        problems.append("a resposta não usa nenhum fato da resposta base")
    return problems


# --------------------------------------------------------------------------- fronteiras F3 e F4


@dataclass
class PositionSchema:
    """O que o extrator pode devolver nesta posição (bloco 7 do envelope)."""

    position: str
    events: frozenset[str]          # eventos propostos permitidos (sempre inclui fora_da_lista)
    intents: frozenset[str]         # enum fechado de intenções desta posição
    fields: frozenset[str]          # campos que podem ser extraídos aqui


@dataclass
class Envelope:
    state: ConversationState
    message: str
    last_agent_utterance: str
    schema: PositionSchema
    max_chars: int = 4000


def verify_envelope(env: Envelope, positions: frozenset[str]) -> list[str]:
    """F3: o que entra no extrator. Reprovou → o modelo não é chamado."""
    problems: list[str] = []
    if env.state.position not in positions:
        problems.append(f"posição fora do enum: {env.state.position}")
    if env.schema.position != env.state.position:
        problems.append("schema montado para outra posição")
    if "fora_da_lista" not in env.schema.events:
        problems.append("schema sem saída fora_da_lista")
    q = env.state.open_question
    if q is not None and q.kind == "opcoes" and not q.options:
        problems.append("pergunta de opções sem opções")
    if not env.message.strip():
        problems.append("mensagem vazia")
    if len(env.message) + len(env.last_agent_utterance) > env.max_chars:
        problems.append("envelope acima do teto")
    return problems


@dataclass
class ExtractionProposal:
    """Saída do extrator: uma hipótese de leitura, com evidência literal."""

    event: str
    intent: str | None = None
    fields: dict[str, str] = field(default_factory=dict)      # campo -> valor como escrito
    option_id: str | None = None                               # opção escolhida (id do catálogo)
    evidence: list[str] = field(default_factory=list)          # trechos literais da mensagem atual
    momento: str = "neutro"                                    # leitura do momento (enum MOMENTOS)
    momento_evidence: list[str] = field(default_factory=list)  # trechos literais que mostram o momento


@dataclass
class Catalog:
    option_ids: frozenset[str] = frozenset()
    parsers: dict[str, "re.Pattern[str]"] = field(default_factory=dict)  # campo -> regex do parser


def verify_extraction(
    proposal: ExtractionProposal, message: str, schema: PositionSchema, catalog: Catalog
) -> tuple[ExtractionProposal, list[str]]:
    """F4: o que sai do extrator. Devolve a proposta saneada e os motivos.

    Reprova de formato (schema) pede um reparo; reprova de trecho ou de catálogo não:
    o elemento cai e, se nada sobrar, o evento vira ``fora_da_lista``.
    """
    problems: list[str] = []
    text = _norm(message)
    # 1. schema e enums da posição
    if proposal.event not in schema.events:
        problems.append(f"evento fora do schema da posição: {proposal.event}")
        return ExtractionProposal(event="fora_da_lista"), problems
    if proposal.intent is not None and proposal.intent not in schema.intents:
        problems.append(f"intenção fora do enum: {proposal.intent}")
        proposal.intent = None
    for f in list(proposal.fields):
        if f not in schema.fields:
            problems.append(f"campo fora do schema: {f}")
            del proposal.fields[f]
    # 2. trecho literal na mensagem atual
    kept = [e for e in proposal.evidence if _norm(e) in text]
    if len(kept) != len(proposal.evidence):
        problems.append("trecho que não existe na mensagem atual")
    proposal.evidence = kept
    # 3. catálogo
    if proposal.option_id is not None and proposal.option_id not in catalog.option_ids:
        problems.append(f"opção fora do catálogo: {proposal.option_id}")
        proposal.option_id = None
    # 4. parser vence o modelo
    for f, pattern in catalog.parsers.items():
        if f in proposal.fields:
            m = pattern.search(message)
            if m is None:
                problems.append(f"valor de {f} não confirmado pelo parser")
                del proposal.fields[f]
            elif _norm(m.group(0)) != _norm(proposal.fields[f]):
                proposal.fields[f] = m.group(0)
    # 5. momento: enum fechado e evidência literal; sem isso, neutro. Nunca muda o evento.
    if proposal.momento not in MOMENTOS:
        problems.append(f"momento fora do enum: {proposal.momento}")
        proposal.momento, proposal.momento_evidence = "neutro", []
    kept_m = [e for e in proposal.momento_evidence if _norm(e) in text]
    if proposal.momento != "neutro" and not kept_m:
        problems.append("momento sem evidência literal")
        proposal.momento = "neutro"
    proposal.momento_evidence = kept_m if proposal.momento != "neutro" else []
    if proposal.event != "fora_da_lista" and not proposal.evidence:
        problems.append("evento sem evidência literal")
        proposal.event = "fora_da_lista"
    return proposal, problems


# --------------------------------------------------------------------------- saída

SendDecision = Literal["enviar", "refazer", "descartar"]


def before_send(turn_last_message_id: str, current_last_message_id: str, state: ConversationState) -> SendDecision:
    """Turno obsoleto e um escritor só."""
    if state.human_active or state.position == "transferida":
        return "descartar"
    if turn_last_message_id != current_last_message_id:
        return "refazer"
    return "enviar"
