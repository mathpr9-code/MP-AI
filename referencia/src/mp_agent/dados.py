"""Modelo de dados: a leitura que liga o banco à árvore do Investigar (decisões de 29 e 30/12/2026).

O banco guarda cada fato em um lugar só (`db/migrations/`). A IA não lê tabela: lê a visão `fato`,
uma linha por fato, com endereço, atributo, dono, contexto, valor, origem, validade, destaque e a marca de dado pessoal. O pacote do
cliente aponta cada tipo de assunto para um endereço (`TipoAssunto.fonte`); o Investigar pede por
atributo, e a ponta só fecha com o que veio daqui.

    migrar()              aplica os arquivos de db/migrations/ em ordem, uma vez cada
    fonte_do_banco()      a `Fonte` que o núcleo recebe: (tipo de assunto, chaves) -> fatos em dia, com origem
    conferir_alcance()    T4: todo assunto da IA chega ao dado, todo dado tem caminho, nenhum fato vencido
    conferir_restricoes() T4: a validade é do banco: chave primária, campo preenchido, referência

Aqui a conexão é SQLite, da biblioteca padrão, para a prova rodar sem servidor. No projeto é Postgres:
mesmo SQL e mesma visão; mudam quem abre a conexão, o marcador de parâmetro (`%s` no lugar de `?`) e
a consulta de `conferir_restricoes`, que passa a ler o `information_schema`.
"""
from __future__ import annotations

import sqlite3
from collections import defaultdict
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

from .conversa import Fato, Fonte, Pacote

TODOS = "todos"                                   # contexto que vale para qualquer pedido
FORMATOS = {
    "centavos": lambda v: f"R$ {int(v) // 100},{int(v) % 100:02d}",
    "minutos": lambda v: f"{v} min",
}
NOMEIA_O_DONO = "nome"                            # o valor já diz de quem é: não repete o dono no texto
SEM_PRAZO = ("valido_ate",)                       # únicas colunas que podem ficar vazias
LER_TUDO = "SELECT endereco, atributo, dono, contexto, valor, unidade, origem, atualizado_em, valido_ate, destaque, pessoal FROM fato ORDER BY endereco, atributo, dono, contexto, origem"
TABELAS = "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
COLUNAS = "SELECT name, \"notnull\", pk FROM pragma_table_info(?) ORDER BY cid"
REFERENCIAS = "SELECT \"from\" FROM pragma_foreign_key_list(?)"


@dataclass(frozen=True)
class Linha:
    """Uma linha da visão `fato`."""

    endereco: str
    atributo: str
    dono: str
    contexto: str
    valor: str
    unidade: str
    origem: str
    atualizado_em: str
    valido_ate: str               # "" = sem prazo
    destaque: str = "0"           # ordem entre os itens principais do assunto; "0" = não é
    pessoal: str = "0"            # "1" = dado pessoal: nunca entra no cache de resposta

    def vencido(self, hoje: date) -> bool:
        return bool(self.valido_ate) and self.valido_ate < hoje.isoformat()


@contextmanager
def abrir(caminho: str = ":memory:") -> Iterator[sqlite3.Connection]:
    con = sqlite3.connect(caminho)
    con.execute("PRAGMA foreign_keys = ON")       # no SQLite a referência só é cobrada se pedida
    try:
        yield con
    finally:
        con.close()


def migrar(con: sqlite3.Connection, pasta: Path) -> list[str]:
    """Aplica cada .sql da pasta, em ordem de nome, uma vez só. Devolve os que aplicou agora."""
    con.execute("CREATE TABLE IF NOT EXISTS migracao (arquivo TEXT PRIMARY KEY, aplicada_em TEXT NOT NULL)")
    feitas = {arquivo for (arquivo,) in con.execute("SELECT arquivo FROM migracao")}
    aplicadas = []
    for arq in sorted(pasta.glob("*.sql")):
        if arq.name in feitas:
            continue
        con.executescript(arq.read_text(encoding="utf-8"))
        con.execute("INSERT INTO migracao (arquivo, aplicada_em) VALUES (?, ?)", (arq.name, datetime.now(tz=UTC).isoformat()))
        aplicadas.append(arq.name)
    con.commit()
    return aplicadas


def ler(con: sqlite3.Connection) -> list[Linha]:
    return [Linha(*(str(v) if v is not None else "" for v in linha)) for linha in con.execute(LER_TUDO)]


def _texto(linha: Linha, donos_que_sao_chave: set[str]) -> str:
    valor = FORMATOS.get(linha.unidade, str)(linha.valor)
    return f"{valor} ({linha.dono})" if linha.dono in donos_que_sao_chave and linha.unidade != NOMEIA_O_DONO else valor


def fonte_do_banco(con: sqlite3.Connection, pacote: Pacote, hoje: date) -> Fonte:
    """A fonte do Investigar. Chave que é dono filtra pelo dono; chave que é contexto filtra pelo contexto.

    Fato do negócio (dono que não é chave do pacote) vale para qualquer dono pedido. Dono que não tem
    o fato não recebe o de outro, e fato vencido não é dito: sai vazio, e o Investigar registra a lacuna.
    """

    def fonte(tipo: str, chaves: dict[str, str]) -> list[Fato]:
        endereco = pacote.tipos[tipo].fonte if tipo in pacote.tipos else ""
        if not endereco:
            return []
        modelo = ler(con)
        donos = {x.dono for x in modelo} & set(pacote.chaves)
        contextos = {x.contexto for x in modelo} & set(pacote.chaves)
        linhas = [x for x in modelo if x.endereco == endereco and not x.vencido(hoje)]
        for chave in chaves:
            if chave in donos:
                linhas = [x for x in linhas if x.dono == chave or x.dono not in donos]
            elif chave in contextos:
                linhas = [x for x in linhas if x.contexto in (chave, TODOS)]
        return [Fato(f"{x.origem}:{x.atributo}", x.atributo, _texto(x, donos), x.origem, destaque=int(x.destaque),
                     contexto="" if x.contexto == TODOS else x.contexto,
                     dono=x.dono if x.dono in donos and x.unidade != NOMEIA_O_DONO else "",
                     atualizado_em=x.atualizado_em, pessoal=x.pessoal == "1") for x in linhas]

    return fonte


def conferir_alcance(con: sqlite3.Connection, pacote: Pacote, hoje: date) -> list[str]:
    """Teste de alcance. Lista vazia: todo assunto da IA chega a dado em dia e todo dado tem caminho até a IA."""
    problemas: list[str] = []
    modelo = ler(con)
    em_dia: dict[str, list[Linha]] = defaultdict(list)
    for linha in modelo:
        if not linha.vencido(hoje):
            em_dia[linha.endereco].append(linha)
    enderecos = {x.endereco for x in modelo}
    apontados: set[str] = set()
    for tipo in pacote.tipos.values():
        if tipo.destino != "ia" or tipo.acao != "responder":
            continue
        if not tipo.fonte:
            problemas.append(f"{tipo.id}: tipo de assunto da IA sem endereço no modelo (fonte)")
            continue
        apontados.add(tipo.fonte)
        if tipo.fonte not in enderecos:
            problemas.append(f"{tipo.id}: {tipo.fonte} não existe no modelo ou está sem dado")
            continue
        com_dado = {x.atributo for x in em_dia[tipo.fonte]}
        no_modelo = {x.atributo for x in modelo if x.endereco == tipo.fonte}
        problemas += [f"{tipo.id}: atributo {a!r} sem dado em {tipo.fonte}" for a in tipo.atributos if a not in com_dado]
        problemas += [f"{tipo.id}: {a!r} existe em {tipo.fonte} e não está nos atributos do tipo; a IA não alcança" for a in sorted(no_modelo - set(tipo.atributos))]
    problemas += [f"{e} existe no modelo e nenhum tipo de assunto aponta para ele; a IA não alcança" for e in sorted(enderecos - apontados)]
    lugares: dict[tuple[str, str, str, str], list[str]] = defaultdict(list)
    for linha in modelo:
        if not linha.dono or not linha.origem:
            problemas.append(f"{linha.endereco}: {linha.atributo!r} sem {'dono' if not linha.dono else 'origem'} ({linha.origem or linha.dono})")
            continue
        if linha.vencido(hoje):
            problemas.append(f"{linha.endereco}: {linha.atributo!r} de {linha.dono} ({linha.contexto}) venceu em {linha.valido_ate} ({linha.origem})")
        lugares[(linha.endereco, linha.atributo, linha.dono, linha.contexto)].append(linha.origem)
    for (endereco, atributo, dono, contexto), origens in lugares.items():
        if len(origens) > 1:
            problemas.append(f"{endereco}: {atributo!r} de {dono} ({contexto}) está em dois lugares: {', '.join(origens)}")
    return problemas


def conferir_restricoes(con: sqlite3.Connection, opcionais: tuple[str, ...] = SEM_PRAZO) -> list[str]:
    """A validade do dado é do banco. Toda tabela tem chave primária, campo preenchido e referência declarada."""
    problemas: list[str] = []
    for (tabela,) in con.execute(TABELAS).fetchall():
        colunas = con.execute(COLUNAS, (tabela,)).fetchall()
        referenciadas = {de for (de,) in con.execute(REFERENCIAS, (tabela,))}
        if not any(pk for _, _, pk in colunas):
            problemas.append(f"{tabela}: sem chave primária")
        for nome, preenchido, pk in colunas:
            if not preenchido and not pk and nome not in opcionais:
                problemas.append(f"{tabela}.{nome}: aceita vazio (falta NOT NULL)")
            if nome.endswith("_id") and nome not in referenciadas:
                problemas.append(f"{tabela}.{nome}: sem referência para a tabela de origem (falta a chave estrangeira)")
    return problemas
