"""Pacote e banco do exemplo da referência: uma clínica fictícia (`db/migrations/`, `db/exemplo.sql`).

Serve aos testes, ao teste de alcance e às linhas de comando (`--pacote mp_agent.exemplo:PACOTE
--fonte mp_agent.exemplo:fonte`). No projeto, o pacote vem de `docs/conversation/respostas.yaml` e a
conexão é a do banco do cliente.
"""
from __future__ import annotations

import re
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from .conversa import Fato, Pacote, TipoAssunto
from .dados import abrir, fonte_do_banco, migrar

BANCO = Path(__file__).resolve().parents[2] / "db"

PACOTE = Pacote(
    tipos={
        "limpeza": TipoAssunto("limpeza", ("limpeza", "profilaxia"), "ia", atributos=("preco", "duracao", "profissional"), fonte="servico/limpeza"),
        "clareamento": TipoAssunto("clareamento", ("clareamento",), "ia", atributos=("preco", "duracao", "profissional"), fonte="servico/clareamento"),
        "agendar": TipoAssunto("agendar", ("agendar", "marcar"), "ia", acao="executar", campos=("servico", "data")),
        "convenio": TipoAssunto("convenio", ("convênio", "plano"), "equipe", acao="transferir"),
    },
    chaves={"ana": ("ana",), "bia": ("bia",), "adulto": ("adulto",), "infantil": ("infantil", "criança")},
    parsers={"servico": re.compile(r"\b(limpeza|clareamento)\b", re.IGNORECASE), "data": re.compile(r"\b(segunda|terça|quarta|quinta|sexta)\b", re.IGNORECASE)},
    formas_conferidas={
        "check_de_fechamento": {"nada_mais": ("não", "só isso", "obrigado"), "faltou_algo": ("faltou",)},
        "confirmacao_acao": {"aceitou": ("sim", "pode"), "recusou": ("não",)},
        "confirmacao_transferencia": {"aceitou": ("sim", "pode ser"), "recusou": ("não",)},
    },
)


@contextmanager
def abrir_exemplo() -> Iterator[sqlite3.Connection]:
    with abrir() as con:
        migrar(con, BANCO / "migrations")
        con.executescript((BANCO / "exemplo.sql").read_text(encoding="utf-8"))
        con.commit()
        yield con


def fonte(tipo: str, chaves: dict[str, str]) -> list[Fato]:
    """Fonte para as linhas de comando: abre o banco do exemplo a cada leitura."""
    with abrir_exemplo() as con:
        return fonte_do_banco(con, PACOTE, date.today())(tipo, chaves)
