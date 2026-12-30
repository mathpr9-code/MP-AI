"""Gerenciamento da conversa por assuntos, sem modelo.

Decisão de 28/12/2026 (`docs/decisoes/2026-12-28-gerenciamento-da-conversa.md`). Um modelo de
estado só para as seis etapas; tudo que fica em volta do modelo, em código puro.

    1 Entrada      carregar_contexto()    F3: o que foi enviado, o que se espera, a lista fechada de alvos
    2 Interpretar  verificar_traducao()   F4: trecho literal, cobertura, parser vence o modelo
                   ligar()                código primeiro (âncora literal); modelo só no que sobrar
                   verificar_ligacao()    F4b: alvo na lista, resposta admitida, conferida ou não
    3 Investigar   aplicar_expectativa()  efeito da resposta à pergunta aberta, só com ligação conferida
                   investigar()           a árvore por assunto: escopo, fonte, filtro, coleta, lacuna
    4-6            decidir()              orientação do assunto ativo; transições com guarda (G0 a G8)
                   aplicar_decisao()      F5 e F9: versão e dono conferidos; grava expectativa e fatos ditos
                   registrar()            registro do turno, só acréscimo; rastro() para ler

O modelo entra em dois pontos e só nesses dois: a tradução (lista de trechos, sem ver o estado) e
os apontamentos da ligação (escolha numa lista fechada montada aqui). Nenhuma das duas saídas muda
o estado sem passar pela verificação. O texto da fala é do redator (`redacao.py`), fora daqui.
"""
from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from typing import Literal

# --------------------------------------------------------------------------- pacote do cliente

Destino = Literal["ia", "equipe"]
Acao = Literal["responder", "transferir", "coletar", "executar"]

ATOS = frozenset({"pedido", "pergunta", "informacao", "confirmacao", "negacao", "correcao", "agradecimento", "despedida", "pede_humano", "outro"})
CONECTIVOS = frozenset({"e", "ou", "mas", "que", "por", "porque", "pois", "tambem", "também", "ai", "aí", "entao", "então", "pra", "para", "de", "do", "da", "o", "a", "os", "as", "um", "uma", "ne", "né", "na", "no", "em", "com", "se", "ja", "já"})
ORDINAIS = {"primeira": 1, "primeiro": 1, "segunda": 2, "segundo": 2, "terceira": 3, "terceiro": 3, "quarta": 4, "quarto": 4}


@dataclass(frozen=True)
class TipoAssunto:
    """Uma linha do pacote do cliente: o que o agente sabe fazer com um assunto."""

    id: str
    termos: tuple[str, ...]
    destino: Destino
    acao: Acao = "responder"
    atributos: tuple[str, ...] = ()           # o que a fonte sabe responder sobre o assunto
    campos: tuple[str, ...] = ()              # coletar/executar: o que falta pedir ao cliente, em ordem
    fonte: str = ""                           # endereço no modelo de dados (visão `fato`); ver dados.py


@dataclass(frozen=True)
class TipoPergunta:
    """Entrada do catálogo de perguntas: o que a IA pode perguntar e o que cada resposta causa."""

    id: str
    respostas: dict[str, str]                 # resposta admitida -> efeito (código)

    def __post_init__(self) -> None:
        efeitos = list(self.respostas.values())
        if len(set(efeitos)) != len(efeitos):
            raise ValueError(f"pergunta {self.id}: duas respostas levam ao mesmo efeito")


CATALOGO_PADRAO: dict[str, TipoPergunta] = {
    "check_de_fechamento": TipoPergunta("check_de_fechamento", {"nada_mais": "fechar_assunto", "faltou_algo": "perguntar_o_que_faltou"}),
    "escolha": TipoPergunta("escolha", {"<opcao>": "abrir_ponta"}),
    "coleta": TipoPergunta("coleta", {"<valor>": "preencher"}),
    "confirmacao_acao": TipoPergunta("confirmacao_acao", {"aceitou": "executar", "recusou": "perguntar_o_que_mudar"}),
    "confirmacao_transferencia": TipoPergunta("confirmacao_transferencia", {"aceitou": "transferir", "recusou": "manter"}),
}


@dataclass(frozen=True)
class Pacote:
    tipos: dict[str, TipoAssunto]
    perguntas: dict[str, TipoPergunta] = field(default_factory=lambda: dict(CATALOGO_PADRAO))
    ocasioes: dict[str, tuple[str, ...]] = field(default_factory=dict)     # ocasião -> termos
    chaves: dict[str, tuple[str, ...]] = field(default_factory=dict)       # valor de chave -> termos
    termos_humano: tuple[str, ...] = ("atendente", "humano", "pessoa", "alguém")
    formas_conferidas: dict[str, dict[str, tuple[str, ...]]] = field(default_factory=dict)  # tipo de pergunta -> resposta -> formas
    parsers: dict[str, re.Pattern[str]] = field(default_factory=dict)    # campo -> regex (o parser vence o modelo)
    limite_esclarecimento: int = 2
    limite_itens: int = 5                     # pedido sem atributo: quantos fatos saem numa resposta
    limite_explicacoes: int = 2               # a mesma pergunta pela terceira vez vai para a equipe


@dataclass(frozen=True)
class Fato:
    id: str
    atributo: str
    texto: str
    fonte: str
    ocasioes: tuple[str, ...] = ()            # marcado para um contexto: só sai quando pedido
    destaque: int = 0                         # ordem entre os itens principais do assunto, definida com o cliente; 0 = não é
    contexto: str = ""                        # o que restringe o fato (adulto, infantil); "" = vale para qualquer pedido
    dono: str = ""                            # de quem é o fato, quando isso o distingue (unidade, vendedor); "" = do negócio
    atualizado_em: str = ""                   # data da última atualização na fonte; muda a chave do cache de resposta
    pessoal: bool = False                     # dado pessoal: nunca entra no cache de resposta


Fonte = Callable[[str, dict[str, str]], list[Fato]]   # (tipo de assunto, chaves) -> fatos; [] = sem dado

# --------------------------------------------------------------------------- estado

SituacaoAssunto = Literal["aberto", "ativo", "aguardando_cliente", "resolvido", "para_equipe"]
SituacaoPonta = Literal["aberta", "respondida", "a_esclarecer", "sem_dado"]


@dataclass
class Ponta:
    id: str
    atributo: str | None                      # atributo pedido, ou campo a coletar
    situacao: SituacaoPonta = "aberta"
    fatos: list[str] = field(default_factory=list)
    opcoes: list[str] = field(default_factory=list)
    valor: str | None = None                  # coleta: o valor lido pelo parser


@dataclass
class Assunto:
    id: str
    tipo: str | None                          # None = lacuna de cobertura
    trechos: list[str]
    situacao: SituacaoAssunto = "aberto"
    para: str = "cliente"
    chaves: dict[str, str] = field(default_factory=dict)
    ocasiao: str | None = None
    pontas: list[Ponta] = field(default_factory=list)
    fatos_ditos: list[str] = field(default_factory=list)
    repeticoes: dict[str, int] = field(default_factory=dict)   # fatos pedidos de novo -> vezes que a mesma pergunta voltou
    confirmado: bool = False                  # executar: aceite registrado

    def pontas_abertas(self) -> list[Ponta]:
        return [p for p in self.pontas if p.situacao in ("aberta", "a_esclarecer")]

    def campos_vazios(self) -> list[Ponta]:
        return [p for p in self.pontas if p.valor is None and p.situacao == "aberta" and not p.fatos]


@dataclass
class Expectativa:
    id: str
    tipo: str
    assunto: str | None
    texto_enviado: str
    respostas: dict[str, str]                 # resposta admitida -> efeito
    turno: str
    campo: str | None = None                  # coleta: qual campo se espera
    situacao: Literal["aberta", "cumprida", "substituida", "expirada"] = "aberta"
    expira_em_turnos: int = 2


@dataclass
class Conversa:
    id: str
    versao: int = 0
    dono: Literal["agente", "humano"] = "agente"
    assunto_ativo: str | None = None
    assuntos: list[Assunto] = field(default_factory=list)
    expectativa: Expectativa | None = None
    ultima_fala: str = ""
    ultima_mensagem_id: str = ""              # F9: turno obsoleto
    esclarecimentos_seguidos: int = 0
    turnos: list[RegistroTurno] = field(default_factory=list)   # só acréscimo

    def assunto(self, id_: str) -> Assunto:
        return next(a for a in self.assuntos if a.id == id_)

    def abertos(self) -> list[Assunto]:
        return [a for a in self.assuntos if a.situacao in ("aberto", "ativo", "aguardando_cliente")]

    def para_equipe(self) -> list[Assunto]:
        return [a for a in self.assuntos if a.situacao == "para_equipe"]


# --------------------------------------------------------------------------- 1 Entrada (F3)


@dataclass(frozen=True)
class Alvo:
    id: str
    classe: Literal["expectativa", "assunto", "tipo"]
    rotulo: str
    respostas: tuple[str, ...] = ()           # só para expectativa


@dataclass(frozen=True)
class Contexto:
    conversa: str
    versao: int
    ultima_fala: str
    expectativa: Expectativa | None
    alvos: tuple[Alvo, ...]                   # a lista fechada que o modelo pode apontar
    problemas: tuple[str, ...] = ()


def carregar_contexto(c: Conversa, pacote: Pacote) -> Contexto:
    """F3. Ficha da Entrada. Se algo não fecha, o modelo não é chamado (problemas != ())."""
    problemas: list[str] = []
    if c.dono != "agente":
        problemas.append("dono da conversa não é o agente")
    if c.assunto_ativo and c.assunto_ativo not in {a.id for a in c.assuntos}:
        problemas.append("assunto ativo não existe")
    exp = c.expectativa if c.expectativa and c.expectativa.situacao == "aberta" else None
    if exp and exp.texto_enviado != c.ultima_fala:
        problemas.append("expectativa aberta não corresponde à última fala enviada")
    if exp and exp.tipo == "escolha" and not [r for r in exp.respostas if r != "<opcao>"]:
        problemas.append("pergunta de escolha sem opções")
    alvos: list[Alvo] = []
    if exp:
        alvos.append(Alvo(exp.id, "expectativa", exp.tipo, tuple(exp.respostas)))
    for a in c.abertos():
        alvos.append(Alvo(a.id, "assunto", a.tipo or "lacuna"))
    for t in pacote.tipos.values():
        alvos.append(Alvo(t.id, "tipo", t.id))
    return Contexto(c.id, c.versao, c.ultima_fala, exp, tuple(alvos), tuple(problemas))


# --------------------------------------------------------------------------- 2 Interpretar: traduzir (F4)


@dataclass
class Trecho:
    """Saída do extrator: pedaço literal da mensagem, ato e menções como escritas."""

    id: str
    texto: str
    ato: str
    mencoes: list[str] = field(default_factory=list)


def _norm(s: str) -> str:
    """Caixa, espaços e acentos: 'horário' e 'horario' são a mesma forma; o literal continua sendo exigido."""
    sem_acento = "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", sem_acento.strip().lower())


def _palavras(s: str) -> list[str]:
    return re.findall(r"[\wÀ-ÿ]+", s.lower())


def verificar_traducao(trechos: list[Trecho], mensagem: str) -> tuple[list[Trecho], list[str]]:
    """F4. Devolve os trechos aceitos e os motivos. Trecho sem prova na mensagem cai."""
    problemas: list[str] = []
    msg = _norm(mensagem)
    aceitos: list[Trecho] = []
    coberto: list[tuple[int, int]] = []
    for t in trechos:
        if t.ato not in ATOS:
            problemas.append(f"{t.id}: ato fora do enum: {t.ato}")
            continue
        pos = msg.find(_norm(t.texto))
        if pos < 0 or not t.texto.strip():
            problemas.append(f"{t.id}: trecho não existe na mensagem")
            continue
        fim = pos + len(_norm(t.texto))
        if any(pos < b and a < fim for a, b in coberto):
            problemas.append(f"{t.id}: trecho sobreposto")
            continue
        if any(_norm(m) not in _norm(t.texto) for m in t.mencoes):
            problemas.append(f"{t.id}: menção fora do trecho")
            t.mencoes = [m for m in t.mencoes if _norm(m) in _norm(t.texto)]
        coberto.append((pos, fim))
        aceitos.append(t)
    sobra = msg
    for a, b in sorted(coberto, reverse=True):
        sobra = sobra[:a] + " " + sobra[b:]
    residuo = [w for w in _palavras(sobra) if w not in CONECTIVOS]
    if residuo:
        problemas.append(f"cobertura: texto sem trecho: {' '.join(residuo)}")
    return aceitos, problemas


# --------------------------------------------------------------------------- 2 Interpretar: ligar (F4b)


@dataclass
class Ligacao:
    trecho: str
    alvo: str | None                          # id do alvo ou None (nenhum)
    classe: Literal["expectativa", "assunto", "tipo", "nenhum"]
    resposta: str | None = None               # só quando a classe é expectativa
    ancora: str | None = None                 # a prova literal; None = marca não conferida
    conferida: bool = False
    chaves: dict[str, str] = field(default_factory=dict)
    ocasiao: str | None = None
    para: str | None = None
    valores: dict[str, str] = field(default_factory=dict)   # campo -> valor lido pelo parser


@dataclass(frozen=True)
class Apontamento:
    """O que o modelo devolve para um trecho que o código não ligou: um id da lista fechada."""

    trecho: str
    alvo: str | None
    resposta: str | None = None


def _termo_presente(texto: str, termos: tuple[str, ...]) -> str | None:
    t = _norm(texto)
    for termo in termos:
        if re.search(rf"\b{re.escape(_norm(termo))}\b", t):
            return termo
    return None


def _chaves_no_texto(texto: str, pacote: Pacote) -> dict[str, str]:
    return {valor: termo for valor, termos in pacote.chaves.items() if (termo := _termo_presente(texto, termos))}


def _valores_no_texto(texto: str, pacote: Pacote) -> dict[str, str]:
    return {campo: m.group(0) for campo, rx in pacote.parsers.items() if (m := rx.search(texto))}


def _opcao_escolhida(texto: str, opcoes: list[str]) -> str | None:
    """Opção literal, número ou ordinal. Nada além disso é âncora."""
    t = _norm(texto)
    for o in opcoes:
        if _termo_presente(t, (o,)):
            return o
    m = re.fullmatch(r"(?:opcao\s*|a\s*)?(\d+)\.?", t)
    n = int(m.group(1)) if m else next((v for k, v in ORDINAIS.items() if re.search(rf"\b{k}\b", t)), None)
    return opcoes[n - 1] if n and 1 <= n <= len(opcoes) else None


def ligar(trechos: list[Trecho], ctx: Contexto, c: Conversa, pacote: Pacote, apontamentos: list[Apontamento] | None = None) -> list[Ligacao]:
    """Código primeiro. O modelo só entra, pelos apontamentos, nos trechos que sobraram sem âncora."""
    exp = ctx.expectativa
    out: list[Ligacao] = []
    anterior: Ligacao | None = None
    for t in trechos:
        lig: Ligacao | None = None
        valores = _valores_no_texto(t.texto, pacote)
        # A1 — termo do pacote: tipo de assunto (e assunto aberto do mesmo tipo e chaves, se houver)
        for tipo in pacote.tipos.values():
            termo = _termo_presente(t.texto, tipo.termos)
            if termo:
                chaves = _chaves_no_texto(t.texto, pacote)
                aberto = next((a for a in c.abertos() if a.tipo == tipo.id and (not chaves or a.chaves == chaves or set(a.chaves) < set(chaves))), None)
                if aberto:
                    lig = Ligacao(t.id, aberto.id, "assunto", ancora=termo, conferida=True, chaves=chaves)
                else:
                    lig = Ligacao(t.id, tipo.id, "tipo", ancora=termo, conferida=True, chaves=chaves)
                break
        # A2 — a expectativa aberta: opção oferecida (literal, número, ordinal) ou valor lido pelo parser
        if lig is None and exp:
            opcoes = [r for r in exp.respostas if not r.startswith("<")]
            escolhida = None
            if exp.tipo == "escolha":               # opção literal, número ou ordinal; ou termo do pacote para a opção
                escolhida = _opcao_escolhida(t.texto, opcoes) or next((o for o in opcoes if _termo_presente(t.texto, pacote.chaves.get(o, ()))), None)
            if escolhida:
                lig = Ligacao(t.id, exp.id, "expectativa", resposta=escolhida, ancora=escolhida, conferida=True)
            elif exp.tipo == "coleta" and exp.campo in valores:
                lig = Ligacao(t.id, exp.id, "expectativa", resposta="<valor>", ancora=f"parser:{exp.campo}", conferida=True)
        # A3 — forma já conferida para este tipo de pergunta (dicionário do pacote)
        if lig is None and exp:
            for resposta, formas in pacote.formas_conferidas.get(exp.tipo, {}).items():
                if _norm(t.texto) in {_norm(f) for f in formas} and resposta in exp.respostas:
                    lig = Ligacao(t.id, exp.id, "expectativa", resposta=resposta, ancora=f"forma:{_norm(t.texto)}", conferida=True)
                    break
        # A4 — pedido de humano só com termo do pacote
        if lig is None and t.ato == "pede_humano":
            termo = _termo_presente(t.texto, pacote.termos_humano)
            lig = Ligacao(t.id, "humano", "tipo", ancora=termo, conferida=bool(termo))
        # A5 — informação ou correção sem termo vai com o trecho anterior da mesma mensagem, ou com o assunto ativo
        if lig is None and t.ato in ("informacao", "correcao"):
            if anterior and anterior.classe in ("tipo", "assunto"):
                lig = Ligacao(t.id, anterior.alvo, anterior.classe, ancora=f"segue:{anterior.trecho}", conferida=True)
            elif valores and (dono := (exp.assunto if exp and exp.assunto else c.assunto_ativo)):
                lig = Ligacao(t.id, dono, "assunto", ancora=f"parser:{','.join(valores)}", conferida=True)
        # A6 — sobrou: apontamento do modelo, dentro da lista fechada, como marca não conferida
        if lig is None:
            ap = next((a for a in (apontamentos or []) if a.trecho == t.id), None)
            if ap and ap.alvo:
                alvo = next((a for a in ctx.alvos if a.id == ap.alvo), None)
                lig = Ligacao(t.id, ap.alvo, alvo.classe if alvo else "nenhum", resposta=ap.resposta, ancora=None, conferida=False)
            else:
                lig = Ligacao(t.id, None, "nenhum")
        lig.valores = valores
        lig.ocasiao = next((o for o, termos in pacote.ocasioes.items() if _termo_presente(t.texto, termos)), None)
        m = re.search(r"\b(meu|minha)\s+(\w+)", _norm(t.texto))
        if m and m.group(2) not in ("horario", "pedido", "reserva", "nome", "agendamento"):
            lig.para = m.group(0)
        out.append(lig)
        anterior = lig
    return out


def verificar_ligacao(ligacoes: list[Ligacao], ctx: Contexto) -> tuple[list[Ligacao], list[str]]:
    """F4b. Alvo tem de estar na lista fechada; resposta, entre as admitidas. Reprovou: vira nenhum."""
    problemas: list[str] = []
    ids = {a.id: a for a in ctx.alvos}
    ids["humano"] = Alvo("humano", "tipo", "humano")
    for lig in ligacoes:
        if lig.classe == "nenhum":
            continue
        alvo = ids.get(lig.alvo or "")
        if alvo is None or alvo.classe != lig.classe:
            problemas.append(f"{lig.trecho}: alvo fora da lista: {lig.alvo}")
            lig.alvo, lig.classe, lig.conferida, lig.resposta = None, "nenhum", False, None
            continue
        if lig.classe == "expectativa" and lig.resposta not in set(alvo.respostas):
            problemas.append(f"{lig.trecho}: resposta não admitida: {lig.resposta}")
            lig.alvo, lig.classe, lig.conferida, lig.resposta = None, "nenhum", False, None
    return ligacoes, problemas


# --------------------------------------------------------------------------- 3 Investigar


@dataclass
class Evidencia:
    assunto: str
    ponta: str
    situacao: SituacaoPonta
    fatos: list[Fato]
    fora_do_pedido: list[str]
    repetida: bool = False                    # o cliente repetiu a pergunta: os fatos já foram ditos e saem de novo


@dataclass
class Lacuna:
    turno: str
    trecho: str
    motivo: Literal["sem_tipo", "sem_dado"]
    assunto: str


DISTINGUEM = ("contexto", "dono")               # o que faz a mesma pergunta ter mais de uma resposta na base


def _seq(prefixo: str, n: int) -> str:
    return f"{prefixo}{n}"


def _principais(fatos: list[Fato], limite: int) -> list[Fato]:
    """O que sai quando o cliente não pediu um atributo: os itens em destaque, na ordem do cliente; sem destaque, os primeiros."""
    destacados = sorted((f for f in fatos if f.destaque), key=lambda f: f.destaque)
    return (destacados or fatos)[:limite]


def _para_equipe(c: Conversa, a: Assunto) -> None:
    a.situacao = "para_equipe"
    if c.assunto_ativo == a.id:
        c.assunto_ativo = None


def _dar_contexto(a: Assunto, contextos: dict[str, str]) -> bool:
    """O cliente disse o contexto que faltava: a ponta que esperava a escolha volta a abrir. Devolve se alguma voltou."""
    a.chaves.update(contextos)
    voltou = False
    for p in a.pontas:
        if p.situacao == "a_esclarecer" and set(p.opcoes) & set(contextos):
            p.situacao, p.opcoes, voltou = "aberta", [], True
    if voltou and a.situacao == "aguardando_cliente":
        a.situacao = "aberto"
    return voltou


def _responder_ponta(c: Conversa, a: Assunto, ponta: Ponta, texto: str, pacote: Pacote, fonte: Fonte, turno: str,
                     evidencias: list[Evidencia], lacunas: list[Lacuna]) -> None:
    """O que a base tem sobre o assunto, cruzado com o que foi pedido. Vale para o pedido e para depois da escolha."""
    atributo = ponta.atributo
    fatos = fonte(a.tipo, a.chaves)
    for marca in DISTINGUEM:                        # o que o cliente já disse filtra; fato sem a marca vale para qualquer um
        ditas = {getattr(f, marca) for f in fatos} & set(a.chaves)
        if ditas:
            fatos = [f for f in fatos if not getattr(f, marca) or getattr(f, marca) in ditas]
    if not fatos:
        ponta.situacao, a.situacao = "sem_dado", "para_equipe"
        lacunas.append(Lacuna(turno, texto, "sem_dado", a.id))
        evidencias.append(Evidencia(a.id, ponta.id, "sem_dado", [], []))
        return
    do_contexto = [f for f in fatos if not f.ocasioes or (a.ocasiao in f.ocasioes)]
    usados = [f for f in fatos if f.atributo == atributo] if atributo else do_contexto
    if not usados:                                  # a fonte tem dado do assunto, mas não o que foi pedido: diz o que tem e a equipe cuida do que falta
        tem = _principais([f for f in do_contexto if f.id not in a.fatos_ditos], pacote.limite_itens)
        ponta.situacao, ponta.fatos = "sem_dado", [f.id for f in tem]
        _para_equipe(c, a)
        lacunas.append(Lacuna(turno, texto, "sem_dado", a.id))
        evidencias.append(Evidencia(a.id, ponta.id, "sem_dado", tem, [f.id for f in fatos if f not in tem]))
        return
    for marca in DISTINGUEM:                        # a base tem mais de uma resposta e o cliente não disse o que as distingue
        opcoes = sorted({getattr(f, marca) for f in usados} - {""})
        if len(opcoes) > 1:                         # uma pergunta por vez: primeiro o contexto, depois o dono
            ponta.situacao, ponta.opcoes = "a_esclarecer", opcoes
            evidencias.append(Evidencia(a.id, ponta.id, "a_esclarecer", [], [f.id for f in fatos]))
            return
    novos = [f for f in usados if f.id not in a.fatos_ditos]
    if not novos:                                   # tudo já foi dito: o cliente repetiu a pergunta, não falta dado
        pedido = ",".join(sorted(f.id for f in usados))      # a mesma pergunta = os mesmos fatos, com qualquer palavra
        a.repeticoes[pedido] = a.repeticoes.get(pedido, 0) + 1
        if a.repeticoes[pedido] >= pacote.limite_explicacoes:
            ponta.situacao = "respondida"           # duas explicações não resolveram
            _para_equipe(c, a)
            return
        usados = usados if atributo else _principais(usados, pacote.limite_itens)
        ponta.fatos = [f.id for f in usados]
        evidencias.append(Evidencia(a.id, ponta.id, "aberta", usados, [f.id for f in fatos if f not in usados], repetida=True))
        return
    usados = novos if atributo else _principais(novos, pacote.limite_itens)
    ponta.fatos = [f.id for f in usados]
    evidencias.append(Evidencia(a.id, ponta.id, "aberta", usados, [f.id for f in fatos if f not in usados]))


def aplicar_expectativa(c: Conversa, ligacoes: list[Ligacao]) -> str | None:
    """Efeito da resposta à expectativa aberta, só com ligação conferida. Devolve o efeito aplicado."""
    exp = c.expectativa
    if not exp or exp.situacao != "aberta":
        return None
    resp = next((lig for lig in ligacoes if lig.classe == "expectativa" and lig.conferida), None)
    if resp is None:
        if any(lig.classe in ("tipo", "assunto") for lig in ligacoes):
            exp.situacao = "substituida"            # o cliente trouxe outra coisa
        return None
    exp.situacao = "cumprida"
    efeito = exp.respostas.get(resp.resposta)
    alvo = c.assunto(exp.assunto) if exp.assunto else None
    if efeito == "fechar_assunto" and alvo:
        if any(lig.classe == "assunto" and lig.alvo == alvo.id for lig in ligacoes):
            return "manter"                         # A5: pergunta no mesmo turno vence o fecho
        if not alvo.pontas_abertas():
            alvo.situacao = "resolvido"
            if c.assunto_ativo == alvo.id:
                c.assunto_ativo = None
    if efeito == "abrir_ponta" and alvo:
        _dar_contexto(alvo, {resp.resposta: resp.resposta})
    if efeito == "preencher" and alvo and exp.campo:
        _preencher(alvo, exp.campo, resp.valores[exp.campo])
        if alvo.situacao == "aguardando_cliente":
            alvo.situacao = "aberto"
    if efeito == "executar" and alvo:
        alvo.confirmado = True
        if alvo.situacao == "aguardando_cliente":
            alvo.situacao = "aberto"
    if efeito == "perguntar_o_que_mudar" and alvo and alvo.situacao == "aguardando_cliente":
        alvo.situacao = "aberto"
    return efeito


def _preencher(a: Assunto, campo: str, valor: str) -> None:
    p = next(p for p in a.pontas if p.atributo == campo)
    p.valor, p.situacao = valor, "respondida"
    a.confirmado = False                            # dado novo ou corrigido: a confirmação é refeita


def investigar(c: Conversa, ligacoes: list[Ligacao], trechos: list[Trecho], pacote: Pacote, fonte: Fonte, turno: str) -> tuple[list[Evidencia], list[Lacuna], list[str]]:
    """A árvore por assunto. Só código. Devolve evidências, lacunas e as ligações não conferidas."""
    evidencias: list[Evidencia] = []
    lacunas: list[Lacuna] = []
    nao_conferidas: list[str] = []
    por_id = {t.id: t for t in trechos}
    criado: dict[str, str] = {}                 # trecho -> assunto aberto por ele neste turno
    pedidos: list[tuple[Assunto, Trecho]] = []  # pontas a abrir, depois de completar os assuntos
    for lig in ligacoes:
        t = por_id[lig.trecho]
        if lig.ancora and lig.ancora.startswith("segue:") and lig.ancora[6:] in criado:
            lig.classe, lig.alvo = "assunto", criado[lig.ancora[6:]]
        if not lig.conferida and lig.classe != "nenhum":
            nao_conferidas.append(lig.trecho)      # regra de corte: pode responder dizendo o que entendeu; nunca fecha nem transfere
            if lig.classe == "expectativa":
                continue
        if lig.classe == "nenhum":
            if t.ato in ("pedido", "pergunta"):
                a = Assunto(_seq("A", len(c.assuntos) + 1), None, [t.texto], "para_equipe", para=lig.para or "cliente")
                c.assuntos.append(a)
                lacunas.append(Lacuna(turno, t.texto, "sem_tipo", a.id))
            continue
        if lig.classe == "expectativa":
            continue
        if lig.alvo == "humano":
            c.assuntos.append(Assunto(_seq("A", len(c.assuntos) + 1), "humano", [t.texto], "para_equipe"))
            continue
        if lig.classe == "tipo":
            tipo = pacote.tipos[lig.alvo]
            a = Assunto(_seq("A", len(c.assuntos) + 1), tipo.id, [t.texto], para=lig.para or "cliente", chaves=dict(lig.chaves), ocasiao=lig.ocasiao)
            c.assuntos.append(a)
            criado[lig.trecho] = a.id
            if tipo.acao == "transferir" or (tipo.destino == "equipe" and tipo.acao == "responder"):
                a.situacao = "para_equipe"
                continue
            if tipo.acao in ("coletar", "executar"):
                a.pontas = [Ponta(_seq("P", i + 1), campo) for i, campo in enumerate(tipo.campos)]
        else:
            a = c.assunto(lig.alvo)
            tipo = pacote.tipos[a.tipo]
            if lig.ocasiao and not a.ocasiao:
                a.ocasiao = lig.ocasiao
            if lig.chaves and _dar_contexto(a, lig.chaves):
                continue                            # a resposta veio com o termo do assunto: segue a ponta que esperava, não abre outra
        if tipo.acao in ("coletar", "executar"):
            for campo, valor in lig.valores.items():      # todo valor lido pelo parser preenche ou corrige o campo
                if campo in tipo.campos:
                    _preencher(a, campo, valor)
            continue
        if t.ato in ("informacao", "correcao") and not lig.chaves:
            continue                                # complemento: não abre ponta
        pedidos.append((a, t))
    for a, t in pedidos:
        ponta = Ponta(_seq("P", len(a.pontas) + 1), _termo_presente(t.texto, pacote.tipos[a.tipo].atributos))
        a.pontas.append(ponta)
        _responder_ponta(c, a, ponta, t.texto, pacote, fonte, turno, evidencias, lacunas)
    # ponta que esperava a escolha do cliente e recebeu o contexto neste turno
    for a in c.abertos():
        if pacote.tipos[a.tipo].acao == "responder":
            for ponta in a.pontas:
                if ponta.situacao == "aberta" and not ponta.fatos:
                    _responder_ponta(c, a, ponta, ponta.atributo or a.trechos[-1], pacote, fonte, turno, evidencias, lacunas)
    # ponta com fato ainda não dito, de turno anterior: a evidência volta até ser dita (assunto que esperou a vez, ou
    # que foi para a equipe por faltar o atributo pedido e ainda tem o que dizer)
    for a in [*c.abertos(), *c.para_equipe()]:
        for ponta in a.pontas:
            pendentes = [i for i in ponta.fatos if i not in a.fatos_ditos]
            if ponta.situacao in ("aberta", "sem_dado") and pendentes and not any(e.assunto == a.id and e.ponta == ponta.id for e in evidencias):
                tem = [f for f in fonte(a.tipo, a.chaves) if f.id in pendentes]
                if tem:
                    evidencias.append(Evidencia(a.id, ponta.id, ponta.situacao, tem, []))
    return evidencias, lacunas, nao_conferidas


# --------------------------------------------------------------------------- 4 a 6: decidir e aplicar


@dataclass
class Orientacao:
    """O que a decisão entrega ao redator: conteúdo, nunca frase."""

    movimento: str
    assunto: str | None = None
    fatos: list[Fato] = field(default_factory=list)
    opcoes: list[str] = field(default_factory=list)
    anunciar: list[str] = field(default_factory=list)      # assuntos que ficam para depois
    pergunta: str | None = None                             # tipo do catálogo
    respostas: dict[str, str] = field(default_factory=dict)
    campo: str | None = None                                # coleta: o que pedir
    acao: str | None = None                                 # executar: o que a ferramenta faz
    dados: dict[str, str] = field(default_factory=dict)     # executar: os campos coletados
    nao_conferidas: list[str] = field(default_factory=list)
    falta: list[str] = field(default_factory=list)          # o que foi pedido e a base não tem: dito ao cliente, vai para a equipe
    repetida: bool = False                                  # o cliente repetiu a pergunta: explicar de outro jeito e perguntar se ficou dúvida
    ditos: dict[str, list[str]] = field(default_factory=dict)   # fatos por assunto, quando a fala cobre assunto que não é o ativo
    regra: str = ""

    def fatos_permitidos(self) -> set[str]:
        return {f.id for f in self.fatos}

    def ditos_por_assunto(self) -> dict[str, list[str]]:
        return self.ditos or ({self.assunto: [f.id for f in self.fatos]} if self.assunto and self.fatos else {})


def _com_pergunta(o: Orientacao, pacote: Pacote, tipo: str) -> Orientacao:
    o.pergunta, o.respostas = tipo, dict(pacote.perguntas[tipo].respostas)
    return o


def decidir(c: Conversa, efeito: str | None, evidencias: list[Evidencia], nao_conferidas: list[str], pacote: Pacote, houve_assunto_novo: bool, traducao_reprovada: bool = False) -> Orientacao:
    """Um movimento para o assunto ativo. Cada transição tem a guarda escrita em `regra`."""
    if efeito == "transferir":
        return Orientacao("transfer", regra="G6: aceite registrado na expectativa de transferência")
    if any(a.tipo == "humano" for a in c.para_equipe()):
        return Orientacao("transfer", regra="G6b: pedido explícito de humano, com termo do pacote")
    if c.esclarecimentos_seguidos >= pacote.limite_esclarecimento:
        if c.assunto_ativo:
            c.assunto(c.assunto_ativo).situacao = "para_equipe"
            c.assunto_ativo = None
        return Orientacao("transfer", regra="G8: limite de esclarecimentos; o agente para de perguntar")
    if efeito == "perguntar_o_que_faltou" and c.assunto_ativo:
        return Orientacao("ask_which", c.assunto_ativo, regra="G3: cliente disse que faltou algo")
    if efeito == "perguntar_o_que_mudar":
        return Orientacao("ask_which", c.expectativa.assunto if c.expectativa else None, regra="G4e: cliente recusou a confirmação; pergunta o que mudar")
    if traducao_reprovada and not evidencias and not houve_assunto_novo and efeito is None:
        return Orientacao("ask_which", c.assunto_ativo, regra="F4: trecho reprovado ou texto sem trecho; pergunta dirigida ao que não foi lido")
    if nao_conferidas and not evidencias and not houve_assunto_novo:
        return Orientacao("say_understood", c.assunto_ativo, nao_conferidas=nao_conferidas, regra="corte: marca não conferida")
    if c.assunto_ativo is None:
        prox = next((a for a in c.assuntos if a.situacao in ("aberto", "aguardando_cliente")), None)
        if prox:
            prox.situacao, c.assunto_ativo = "ativo", prox.id
    if c.assunto_ativo:
        a = c.assunto(c.assunto_ativo)
        tipo = pacote.tipos[a.tipo]
        anunciar = [x.id for x in c.assuntos if x.id != a.id and x.situacao in ("aberto", "aguardando_cliente")]
        if tipo.acao in ("coletar", "executar"):
            vazios = a.campos_vazios()
            if vazios:
                o = Orientacao("collect", a.id, anunciar=anunciar, campo=vazios[0].atributo, regra="G4: campo obrigatório vazio; uma pergunta por vez")
                return _com_pergunta(o, pacote, "coleta")
            dados = {p.atributo: p.valor for p in a.pontas}
            if tipo.acao == "coletar":
                a.situacao, c.assunto_ativo = "para_equipe", None
                return decidir(c, None, [], [], pacote, True)
            if not a.confirmado:
                o = Orientacao("confirm", a.id, dados=dados, acao=tipo.id, regra="G4c: ação com consequência exige confirmação explícita")
                return _com_pergunta(o, pacote, "confirmacao_acao")
            a.situacao, c.assunto_ativo = "resolvido", None
            return Orientacao("execute", a.id, dados=dados, acao=tipo.id, regra="G4d: confirmado; executa e segue")
        ev = [e for e in evidencias if e.assunto == a.id]
        com_fato = [e for e in ev if e.situacao == "aberta" and e.fatos]
        if com_fato:
            fatos = [f for e in com_fato for f in e.fatos]
            repetida = any(e.repetida for e in com_fato)
            regra = "G1b: pergunta repetida; o fato sai de novo, explicado de outro jeito" if repetida else "G1: ponta com fato filtrado e ainda não dito"
            o = Orientacao("answer", a.id, fatos=fatos, anunciar=anunciar, nao_conferidas=nao_conferidas, repetida=repetida, regra=regra)
            return _com_pergunta(o, pacote, "check_de_fechamento")
        amplas = [p for p in a.pontas if p.situacao == "a_esclarecer"]
        if amplas:
            o = Orientacao("clarify", a.id, opcoes=amplas[0].opcoes, anunciar=anunciar, regra="G2: pergunta de escolha, com as opções enviadas")
            o.pergunta, o.respostas = "escolha", {op: "abrir_ponta" for op in amplas[0].opcoes}
            return o
        if not a.pontas_abertas():
            return _com_pergunta(Orientacao("check", a.id, anunciar=anunciar, regra="G3: assunto sem pontas abertas"), pacote, "check_de_fechamento")
        return Orientacao("ask_which", a.id, regra="G3b: ponta aberta sem evidência")
    if c.para_equipe():
        if c.expectativa and c.expectativa.tipo == "confirmacao_transferencia" and c.expectativa.situacao == "aberta":
            return Orientacao("ask_which", regra="G5: aguardando aceite")
        o = Orientacao("announce_transfer", anunciar=[a.id for a in c.para_equipe()], regra="G5: nenhum assunto da IA aberto e há assunto para a equipe")
        for e in evidencias:                        # G5b: o que a base tem do assunto é dito junto; o que falta é nomeado
            if e.situacao == "sem_dado":
                o.fatos += e.fatos
                o.falta += [p.atributo for p in c.assunto(e.assunto).pontas if p.id == e.ponta and p.atributo]
                if e.fatos:
                    o.ditos.setdefault(e.assunto, []).extend(f.id for f in e.fatos)
        return _com_pergunta(o, pacote, "confirmacao_transferencia")
    if efeito is None and not evidencias and not houve_assunto_novo:
        return Orientacao("none", regra="G0: cortesia sem pergunta aberta; gravada, sem efeito")
    return Orientacao("close", regra="G7: nada aberto, nada para a equipe")


def aplicar_decisao(c: Conversa, o: Orientacao, texto_enviado: str, turno: str, versao_esperada: int, mensagem_id: str = "") -> list[str]:
    """F5 e F9. Grava expectativa e fatos ditos ANTES do envio. Versão ou dono errados: nada muda."""
    if c.versao != versao_esperada:
        return ["F5: versão do estado mudou durante o turno"]
    if c.dono != "agente":
        return ["F9: humano assumiu; nenhuma mensagem do agente"]
    if mensagem_id and c.ultima_mensagem_id and c.ultima_mensagem_id != mensagem_id:
        return ["F9: mensagem nova chegou; turno obsoleto, refazer"]
    if o.movimento == "transfer":
        c.dono = "humano"
    for assunto_id, ids in o.ditos_por_assunto().items():
        a = c.assunto(assunto_id)
        a.fatos_ditos += [i for i in ids if i not in a.fatos_ditos]
        for p in a.pontas:
            if p.situacao == "aberta" and p.fatos and set(p.fatos) <= set(a.fatos_ditos):
                p.situacao = "respondida"
    if o.movimento in ("clarify", "collect", "confirm") and o.assunto:
        c.assunto(o.assunto).situacao = "aguardando_cliente"
        if c.assunto_ativo == o.assunto:
            c.assunto_ativo = None
    c.esclarecimentos_seguidos = c.esclarecimentos_seguidos + 1 if o.movimento in ("clarify", "ask_which", "say_understood") else 0
    if o.movimento == "none":
        return []
    if o.pergunta:
        c.expectativa = Expectativa(f"E{len(c.turnos) + 1}", o.pergunta, o.assunto, texto_enviado, dict(o.respostas), turno, campo=o.campo)
    elif o.movimento in ("ask_which", "say_understood") and c.expectativa and c.expectativa.situacao == "aberta":
        c.expectativa.texto_enviado = texto_enviado   # a pergunta continua aberta; a fala nova a repete
    else:
        c.expectativa = None
    c.ultima_fala = texto_enviado
    c.versao += 1
    return []


def expirar(c: Conversa, turnos_passados: int) -> None:
    if c.expectativa and c.expectativa.situacao == "aberta" and turnos_passados > c.expectativa.expira_em_turnos:
        c.expectativa.situacao = "expirada"


# --------------------------------------------------------------------------- registro e rastro


@dataclass
class RegistroTurno:
    turno: str
    mensagem: str
    autor: str
    estado_antes: dict
    contexto: dict
    traducao: list[dict]
    verificacao_traducao: list[str]
    ligacoes: list[dict]
    verificacao_ligacao: list[str]
    evidencias: list[dict]
    lacunas: list[dict]
    orientacao: dict
    enviado: str
    estado_depois: dict


def _snapshot(c: Conversa) -> dict:
    return {
        "versao": c.versao, "dono": c.dono, "ativo": c.assunto_ativo,
        "assuntos": [{"id": a.id, "tipo": a.tipo, "situacao": a.situacao, "pontas": [(p.id, p.atributo, p.situacao, p.valor) for p in a.pontas], "ditos": list(a.fatos_ditos)} for a in c.assuntos],
        "expectativa": None if not c.expectativa else {"id": c.expectativa.id, "tipo": c.expectativa.tipo, "situacao": c.expectativa.situacao, "respostas": list(c.expectativa.respostas)},
    }


def registrar(c: Conversa, reg: RegistroTurno) -> None:
    c.turnos.append(reg)


def rastro(reg: RegistroTurno) -> str:
    """A ficha do turno, para ler: o que enviei, o que esperava, o que chegou, onde liguei, o que marquei."""
    linhas = [f"== turno {reg.turno} ({reg.autor}): {reg.mensagem!r}"]
    exp = reg.estado_antes.get("expectativa")
    linhas.append(f"  enviei antes: {reg.contexto['ultima_fala']!r}")
    linhas.append(f"  esperava: {exp['tipo'] + ' ' + str(exp['respostas']) if exp else 'nada'}")
    for t in reg.traducao:
        linhas.append(f"  trecho {t['id']} [{t['ato']}]: {t['texto']!r}")
    for p in reg.verificacao_traducao:
        linhas.append(f"    F4 reprovou: {p}")
    for lig in reg.ligacoes:
        prova = f"âncora {lig['ancora']!r}" if lig["conferida"] else "NÃO CONFERIDA"
        extra = (" resposta=" + str(lig["resposta"]) if lig["resposta"] else "") + (" valores=" + str(lig["valores"]) if lig["valores"] else "")
        linhas.append(f"  ligação {lig['trecho']} → {lig['classe']} {lig['alvo']}{extra} ({prova})")
    for p in reg.verificacao_ligacao:
        linhas.append(f"    F4b reprovou: {p}")
    for e in reg.evidencias:
        linhas.append(f"  investigar {e['assunto']}.{e['ponta']}: {e['situacao']} fatos={e['fatos']} fora_do_pedido={e['fora_do_pedido']}")
    for lac in reg.lacunas:
        linhas.append(f"  LACUNA ({lac['motivo']}) {lac['assunto']}: {lac['trecho']!r}")
    o = reg.orientacao
    if o.get("efeito"):
        linhas.append(f"  expectativa cumprida → efeito {o['efeito']}")
    linhas.append(f"  decisão: {o['movimento']} assunto={o['assunto']} anunciar={o['anunciar']} pergunta={o['pergunta']} não_conferidas={o['nao_conferidas']}  [{o['regra']}]")
    linhas.append(f"  enviado: {reg.enviado!r}")
    d = reg.estado_depois
    linhas.append(f"  estado: ativo={d['ativo']} " + " ".join(f"{a['id']}:{a['tipo']}={a['situacao']}" for a in d["assuntos"]) + f" | expectativa={d['expectativa'] and d['expectativa']['tipo']} | dono={d['dono']}")
    return "\n".join(linhas)


# --------------------------------------------------------------------------- o turno inteiro


def turno(c: Conversa, mensagem: str, traducao: list[Trecho], pacote: Pacote, fonte: Fonte, *,
          apontamentos: list[Apontamento] | None = None, redator: Callable[[Orientacao], str] | None = None,
          autor: str = "cliente", mensagem_id: str = "") -> RegistroTurno:
    """Um turno completo, com a tradução já dada (o modelo fica fora). Função de (estado, mensagem)."""
    tid = f"t{len(c.turnos) + 1}"
    antes = _snapshot(c)
    versao = c.versao
    if mensagem_id:
        c.ultima_mensagem_id = mensagem_id
    ctx = carregar_contexto(c, pacote)
    if ctx.problemas:
        raise ValueError(f"Entrada reprovou: {ctx.problemas}")
    trechos, prob_trad = verificar_traducao([replace(t) for t in traducao], mensagem)
    ligs = ligar(trechos, ctx, c, pacote, apontamentos)
    ligs, prob_lig = verificar_ligacao(ligs, ctx)
    n_antes = len(c.assuntos)
    efeito = aplicar_expectativa(c, ligs)
    evid, lacunas, nao_conf = investigar(c, ligs, trechos, pacote, fonte, tid)
    o = decidir(c, efeito, evid, nao_conf, pacote, len(c.assuntos) > n_antes, bool(prob_trad))
    enviado = (redator or _nota)(o)
    erros = aplicar_decisao(c, o, enviado, tid, versao, mensagem_id)
    if erros:
        raise ValueError(erros)
    reg = RegistroTurno(
        tid, mensagem, autor, antes,
        {"ultima_fala": ctx.ultima_fala, "alvos": [a.id for a in ctx.alvos]},
        [t.__dict__ for t in trechos], prob_trad,
        [lig.__dict__ for lig in ligs], prob_lig,
        [{"assunto": e.assunto, "ponta": e.ponta, "situacao": e.situacao, "fatos": [f.id for f in e.fatos], "fora_do_pedido": e.fora_do_pedido} for e in evid],
        [lac.__dict__ for lac in lacunas],
        {"movimento": o.movimento, "assunto": o.assunto, "anunciar": o.anunciar, "pergunta": o.pergunta, "regra": o.regra,
         "fatos": [f.id for f in o.fatos], "opcoes": o.opcoes, "efeito": efeito, "nao_conferidas": o.nao_conferidas,
         "campo": o.campo, "acao": o.acao, "dados": o.dados, "falta": o.falta, "repetida": o.repetida},
        enviado, _snapshot(c),
    )
    registrar(c, reg)
    return reg


def _nota(o: Orientacao) -> str:
    """Só para o rastro: o conteúdo em forma de nota, não a fala do agente (essa é do redator)."""
    partes = [f"[{o.movimento}]"]
    if o.fatos:
        partes.append("fatos=" + ",".join(f.id for f in o.fatos))
    if o.opcoes:
        partes.append("opções=" + "/".join(o.opcoes))
    if o.campo:
        partes.append(f"pede={o.campo}")
    if o.dados:
        partes.append("dados=" + ",".join(f"{k}={v}" for k, v in o.dados.items()))
    if o.anunciar:
        partes.append("depois=" + ",".join(o.anunciar))
    if o.nao_conferidas:
        partes.append("entendi?=" + ",".join(o.nao_conferidas))
    if o.falta:
        partes.append("falta=" + ",".join(o.falta))
    if o.repetida:
        partes.append("repetida")
    if o.pergunta:
        partes.append(f"pergunta={o.pergunta}")
    return " ".join(partes)


def enviar_fora_do_turno(c: Conversa, texto: str, autor: str, pergunta: TipoPergunta | None = None, assunto: str | None = None) -> None:
    """Mensagem de pessoa, proativa ou do sistema: também grava envio e expectativa."""
    c.ultima_fala = texto
    c.expectativa = Expectativa(f"E{len(c.turnos) + 1}x", pergunta.id, assunto, texto, dict(pergunta.respostas), f"fora{len(c.turnos)}") if pergunta else None
    c.versao += 1
