"""Cache de resposta: a fala aprovada é reaproveitada enquanto os fatos dela não mudam.

A maior parte das mensagens repete as mesmas perguntas. O cache fica entre a orientação e o
redator, depois do Interpretar e do Investigar, que continuam rodando. A chave é o que o
código já decidiu, nunca a semelhança do texto do cliente: duas perguntas parecidas que
pedem coisas diferentes chegam com orientações diferentes, e não se confundem.

    chave()             a chave da orientação, ou None quando a fala não pode ser reaproveitada
    CacheDeResposta     guarda a fala com prazo e conta acertos e faltas (em memória, aqui)
    fala()              procura no cache; sem acerto, chama o redator, confere e guarda

Fato que muda no modelo de dados muda a data de atualização, e com ela a chave: a fala antiga
deixa de ser servida. O prazo é rede de segurança, não a regra.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass, field

from .conversa import Orientacao

PRAZO_PADRAO_S = 24 * 60 * 60


def chave(o: Orientacao, *, cliente: str, momento: str, versoes: dict[str, str]) -> str | None:
    """A chave do cache para esta orientação. None: a fala depende desta conversa e não é guardada."""
    if o.movimento != "answer" or not o.fatos:      # pergunta, transferência, confirmação, ação e check não se guardam
        return None
    if o.repetida or o.falta or o.nao_conferidas or o.anunciar:
        return None                                 # segunda explicação, resposta parcial, "entendi que…" e anúncio de outro assunto
    if any(f.pessoal for f in o.fatos):
        return None                                 # dado pessoal nunca entra
    partes = {
        "cliente": cliente,
        "movimento": o.movimento,
        "pergunta": o.pergunta,
        "fatos": [[f.id, f.atualizado_em] for f in o.fatos],     # na ordem da orientação, que é a ordem da fala
        "momento": momento,
        "versoes": sorted(versoes.items()),
    }
    return hashlib.sha256(json.dumps(partes, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


@dataclass
class CacheDeResposta:
    """Em memória. Em produção a mesma interface fala com o Valkey ou com o banco do projeto."""

    prazo_s: float = PRAZO_PADRAO_S
    acertos: int = 0
    faltas: int = 0
    _entradas: dict[str, tuple[str, float]] = field(default_factory=dict)

    def buscar(self, k: str, agora: float) -> str | None:
        entrada = self._entradas.get(k)
        if entrada is None or agora >= entrada[1]:
            self._entradas.pop(k, None)
            self.faltas += 1
            return None
        self.acertos += 1
        return entrada[0]

    def guardar(self, k: str, texto: str, agora: float) -> None:
        self._entradas[k] = (texto, agora + self.prazo_s)


def fala(cache: CacheDeResposta, o: Orientacao, redigir: Callable[[Orientacao], str], aprovar: Callable[[str], bool], *,
         cliente: str, momento: str, versoes: dict[str, str], agora: float) -> tuple[str, str]:
    """A fala do turno e de onde ela veio: "cache" ou "redator". Só fala aprovada é guardada."""
    k = chave(o, cliente=cliente, momento=momento, versoes=versoes)
    if k is not None:
        guardada = cache.buscar(k, agora)
        if guardada is not None:
            return guardada, "cache"
    texto = redigir(o)
    if k is not None and aprovar(texto):
        cache.guardar(k, texto, agora)
    return texto, "redator"
