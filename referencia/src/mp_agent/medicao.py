"""Medição e replay — a estrutura da Fase 5, sem modelo dentro.

Decisão de 28/12/2026: o framework entrega a estrutura; cada agente tem o seu gold set, o seu
tamanho e as suas particularidades. Aqui ficam só as funções que não mudam de agente para agente:

    comparar_traducao()   o que o modelo devolveu contra o que o gold set espera, por item
    medir()               N passagens do mesmo item: acerto e estabilidade; o resultado da rodada
    replay()              conversas já registradas passam de novo pelo núcleo; sai a lista de divergências
    rodar_replay()        o mesmo, com o que foi lido, rodado e pulado
    registro_da_rodada()  o registro auditável de qualquer rodada: commit, base, casos, o que ficou de fora

Quem chama o modelo é uma função que o agente fornece (`Tradutor`); este módulo nunca chama modelo.
O resultado de `medir()` é o que vai para `docs/evals/rodadas/` e para o experimento do Langfuse.
"""
from __future__ import annotations

import hashlib
import subprocess
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from .conversa import (
    Apontamento,
    Conversa,
    Fonte,
    Pacote,
    Trecho,
    _norm,
    enviar_fora_do_turno,
    turno,
)

# --------------------------------------------------------------------------- gold set

Tradutor = Callable[[str, str | None, str | None], list[Trecho]]
# (mensagem, última fala enviada, tipo da expectativa aberta) -> trechos. É o extrator, de fora.


@dataclass
class ItemGold:
    """Um turno do gold set: a mensagem como chegou e o que um humano marcou."""

    id: str
    mensagem: str
    traducao_esperada: list[Trecho]
    ultima_fala: str | None = None
    expectativa: str | None = None            # tipo do catálogo da pergunta que estava aberta
    ligacao_esperada: dict[str, str] = field(default_factory=dict)   # trecho -> alvo


@dataclass
class Comparacao:
    item: str
    trechos_certos: int      # texto literal igual (sem acento e caixa) e mesmo ato
    trechos_esperados: int
    trechos_a_mais: int      # o modelo devolveu e o gold set não tem
    mencoes_certas: int
    mencoes_esperadas: int

    @property
    def exata(self) -> bool:
        return self.trechos_certos == self.trechos_esperados and self.trechos_a_mais == 0 and self.mencoes_certas == self.mencoes_esperadas


def comparar_traducao(item: ItemGold, obtida: list[Trecho]) -> Comparacao:
    """Compara trecho a trecho. O trecho é o par (texto normalizado, ato); a menção é texto normalizado."""
    esperados = Counter((_norm(t.texto), t.ato) for t in item.traducao_esperada)
    obtidos = Counter((_norm(t.texto), t.ato) for t in obtida)
    certos = sum((esperados & obtidos).values())
    a_mais = sum((obtidos - esperados).values())
    m_esp = Counter(_norm(m) for t in item.traducao_esperada for m in t.mencoes)
    m_obt = Counter(_norm(m) for t in obtida for m in t.mencoes)
    return Comparacao(item.id, certos, sum(esperados.values()), a_mais, sum((m_esp & m_obt).values()), sum(m_esp.values()))


@dataclass
class Rodada:
    """O que uma rodada de medição devolve: números por item e no total, para o ADR e para o experimento."""

    modelo: str
    passagens: int
    itens: int
    acerto_exato: float          # itens em que todas as passagens saíram exatas
    acerto_trechos: float        # trechos certos / trechos esperados, somando tudo
    estabilidade: float          # itens em que as N passagens deram o mesmo resultado
    por_item: list[dict] = field(default_factory=list)

    def resumo(self) -> str:
        return (f"{self.modelo}: {self.itens} itens x {self.passagens} passagens | exato {self.acerto_exato:.0%} | "
                f"trechos {self.acerto_trechos:.0%} | estável {self.estabilidade:.0%}")


def medir(itens: list[ItemGold], tradutor: Tradutor, passagens: int = 5, modelo: str = "?") -> Rodada:
    """Roda cada item N vezes pelo tradutor e compara com o gold set. Sem modelo aqui: ele vem em `tradutor`."""
    por_item, exatos, estaveis, certos, esperados = [], 0, 0, 0, 0
    for item in itens:
        comps = [comparar_traducao(item, tradutor(item.mensagem, item.ultima_fala, item.expectativa)) for _ in range(passagens)]
        chaves = {(c.trechos_certos, c.trechos_a_mais, c.mencoes_certas) for c in comps}
        exato = all(c.exata for c in comps)
        exatos += exato
        estaveis += len(chaves) == 1
        certos += sum(c.trechos_certos for c in comps)
        esperados += sum(c.trechos_esperados for c in comps)
        por_item.append({"item": item.id, "exato": exato, "estavel": len(chaves) == 1,
                         "trechos_certos": [c.trechos_certos for c in comps], "a_mais": [c.trechos_a_mais for c in comps]})
    n = len(itens) or 1
    return Rodada(modelo, passagens, len(itens), exatos / n, certos / (esperados or 1), estaveis / n, por_item)


# --------------------------------------------------------------------------- replay


@dataclass
class TurnoRegistrado:
    """Uma linha do registro do turno exportada de produção, só com o que o replay precisa."""

    conversa: str
    mensagem: str
    autor: str = "cliente"                                  # cliente | agente | equipe
    traducao: list[Trecho] = field(default_factory=list)
    apontamentos: list[Apontamento] = field(default_factory=list)
    movimento: str | None = None                            # o que o agente fez na época
    assunto: str | None = None
    pergunta: str | None = None                             # fala enviada pela equipe: tipo da pergunta, se houve


@dataclass
class Divergencia:
    conversa: str
    turno: int
    mensagem: str
    antes: str      # movimento registrado
    agora: str      # movimento do núcleo novo
    regra: str


@dataclass
class RodadaReplay:
    """O que uma rodada de replay fez, para auditoria: nada fica de fora sem aparecer aqui."""

    lidos: int                                              # linhas do registro, de qualquer autor
    rodados: int                                            # turnos de cliente comparados
    pulados: list[dict] = field(default_factory=list)       # turnos de cliente que não deu para comparar
    divergencias: list[Divergencia] = field(default_factory=list)

    @property
    def aprovada(self) -> bool:
        return not self.pulados and not self.divergencias


def replay(registros: list[TurnoRegistrado], pacote: Pacote, fonte: Fonte) -> tuple[list[Divergencia], int]:
    """As divergências e o total de turnos de cliente. Para o registro auditável, use `rodar_replay`."""
    r = rodar_replay(registros, pacote, fonte)
    return r.divergencias, r.rodados + len(r.pulados)


def rodar_replay(registros: list[TurnoRegistrado], pacote: Pacote, fonte: Fonte) -> RodadaReplay:
    """Passa cada conversa de novo pelo núcleo, na ordem, e devolve onde a decisão mudou.

    Fala enviada por pessoa ou pelo agente antigo entra como `enviar_fora_do_turno`, para que a
    expectativa exista como existiu. Quem compara é o movimento: a frase não entra. Turno de cliente
    sem o movimento da época não tem com o que comparar: entra em `pulados` e reprova a rodada.
    """
    conversas: dict[str, Conversa] = {}
    contagem: Counter[str] = Counter()
    rodada = RodadaReplay(lidos=len(registros), rodados=0)
    for r in registros:
        c = conversas.setdefault(r.conversa, Conversa(r.conversa))
        if r.autor != "cliente":
            pergunta = pacote.perguntas.get(r.pergunta) if r.pergunta else None
            enviar_fora_do_turno(c, r.mensagem, r.autor, pergunta, r.assunto or c.assunto_ativo)
            continue
        contagem[r.conversa] += 1
        try:
            reg = turno(c, r.mensagem, list(r.traducao), pacote, fonte, apontamentos=list(r.apontamentos))
            agora, regra = reg.orientacao["movimento"], reg.orientacao["regra"]
        except ValueError as e:              # Entrada ou F5/F9 reprovaram: é divergência, não erro do replay
            agora, regra = "erro", str(e)
        if not r.movimento:
            rodada.pulados.append({"conversa": r.conversa, "turno": contagem[r.conversa], "motivo": "sem o movimento registrado na época"})
            continue
        rodada.rodados += 1
        if agora != r.movimento:
            rodada.divergencias.append(Divergencia(r.conversa, contagem[r.conversa], r.mensagem, r.movimento, agora, regra))
    return rodada


def registro_da_rodada(tipo: str, base: Path, lidos: int, rodados: int, pulados: list[dict], aprovado: bool, resultado: dict) -> dict:
    """O registro que torna a rodada auditável: em que commit, sobre qual base, quantos casos e o que ficou de fora."""
    arquivos = sorted(a for a in base.rglob("*") if a.is_file()) if base.is_dir() else [base]
    resumo = hashlib.sha256()
    for arq in arquivos:
        resumo.update(arq.name.encode("utf-8"))
        resumo.update(arq.read_bytes())
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
    return {"tipo": tipo, "data": datetime.now(tz=UTC).isoformat(timespec="seconds"), "commit": git.stdout.strip() or "sem-git",
            "base": {"arquivo": base.name, "arquivos": len(arquivos), "sha256": resumo.hexdigest()},
            "lidos": lidos, "rodados": rodados, "pulados": pulados, "aprovado": aprovado, **resultado}


def divergencias_como_dados(rodada: RodadaReplay) -> list[dict]:
    return [asdict(d) for d in rodada.divergencias]
