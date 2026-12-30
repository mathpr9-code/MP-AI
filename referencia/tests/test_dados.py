"""Modelo de dados: a árvore do cliente no banco e a leitura que o Investigar usa (decisão de 29/12/2026).

O exemplo é uma clínica fictícia (`db/exemplo.sql`). A fonte lê do banco; nenhum fato está escrito no teste.
"""
from __future__ import annotations

import sqlite3
from dataclasses import replace
from datetime import date

import pytest

from mp_agent import Conversa, Pacote, TipoAssunto, Trecho, turno
from mp_agent.dados import abrir, conferir_alcance, conferir_restricoes, fonte_do_banco, migrar
from mp_agent.exemplo import PACOTE, abrir_exemplo


@pytest.fixture
def con():
    with abrir_exemplo() as c:
        yield c


HOJE = date(2026, 12, 30)


def pergunta(con, texto: str, pacote: Pacote = PACOTE):
    c = Conversa("c1")
    reg = turno(c, texto, [Trecho("i1", texto, "pergunta")], pacote, fonte_do_banco(con, pacote, HOJE))
    return c, reg


def fatos(reg) -> list[str]:
    return sorted(reg.orientacao["fatos"])


def test_dado001_fato_vem_do_banco_com_dono_e_origem(con) -> None:
    _, reg = pergunta(con, "qual o preço da limpeza adulto com a ana?")
    assert reg.orientacao["movimento"] == "answer"
    assert fatos(reg) == ["profissional_servico#ana/limpeza_adulto:preco"]
    (fato,) = [f for f in fonte_do_banco(con, PACOTE, HOJE)("limpeza", {"ana": "ana", "adulto": "adulto"}) if f.atributo == "preco"]
    assert (fato.texto, fato.fonte) == ("R$ 180,00 (ana)", "profissional_servico#ana/limpeza_adulto")


def test_dado002_servico_dividido_guarda_o_preco_de_cada_dona(con) -> None:
    precos = [f for f in fonte_do_banco(con, PACOTE, HOJE)("limpeza", {"adulto": "adulto"}) if f.atributo == "preco"]
    assert [(f.id, f.dono) for f in precos] == [("profissional_servico#ana/limpeza_adulto:preco", "ana"), ("profissional_servico#bia/limpeza_adulto:preco", "bia")]


def test_dado003_contexto_filtra_o_que_e_de_outro_publico(con) -> None:
    _, reg = pergunta(con, "qual o preço da limpeza infantil?")
    assert fatos(reg) == ["profissional_servico#bia/limpeza_infantil:preco"]


def test_dado004_so_o_atributo_pedido(con) -> None:
    _, reg = pergunta(con, "qual a duração da limpeza infantil?")
    assert fatos(reg) == ["servico#limpeza_infantil:duracao"]


def test_dado005_dona_que_nao_faz_o_servico_e_lacuna_nao_preco_de_outra(con) -> None:
    c, reg = pergunta(con, "qual o preço do clareamento com a bia?")
    assert reg.orientacao["movimento"] == "announce_transfer" and reg.orientacao["falta"] == ["preco"]
    assert fatos(reg) == ["servico#clareamento:duracao"]                             # diz o que tem do assunto; o preço de outra não entra
    assert [lac["motivo"] for lac in reg.lacunas] == ["sem_dado"]
    assert c.assuntos[0].situacao == "para_equipe"


def test_dado006_profissional_inativo_nao_chega_a_ia(con) -> None:
    _, reg = pergunta(con, "qual o preço do clareamento?")
    assert fatos(reg) == ["profissional_servico#ana/clareamento:preco"]


def test_dado007_fato_vencido_nao_e_dito_vira_lacuna(con) -> None:
    con.execute("UPDATE profissional_servico SET valido_ate = '2026-12-29' WHERE profissional_id = 'bia' AND servico_id = 'limpeza_infantil'")
    c, reg = pergunta(con, "qual o preço da limpeza infantil?")
    assert fatos(reg) == ["servico#limpeza_infantil:duracao"] and reg.orientacao["falta"] == ["preco"]   # o preço vencido não é dito
    assert [lac["motivo"] for lac in reg.lacunas] == ["sem_dado"]
    assert c.assuntos[0].situacao == "para_equipe"
    con.execute("UPDATE profissional_servico SET valido_ate = '2026-12-30' WHERE profissional_id = 'bia' AND servico_id = 'limpeza_infantil'")
    _, reg = pergunta(con, "qual o preço da limpeza infantil?")
    assert fatos(reg) == ["profissional_servico#bia/limpeza_infantil:preco"]        # vale até o fim do dia do prazo


def test_alcance_do_exemplo_esta_completo(con) -> None:
    assert conferir_alcance(con, PACOTE, HOJE) == []


def test_alcance_acusa_fato_vencido(con) -> None:
    con.execute("UPDATE servico SET valido_ate = '2026-11-30' WHERE id = 'clareamento'")
    assert conferir_alcance(con, PACOTE, HOJE) == [
        "clareamento: atributo 'duracao' sem dado em servico/clareamento",
        "servico/clareamento: 'duracao' de clinica (adulto) venceu em 2026-11-30 (servico#clareamento)",
    ]


def test_qualidade_o_banco_recusa_dado_invalido(con) -> None:
    assert conferir_restricoes(con) == []
    for sql in (
        "INSERT INTO profissional_servico (profissional_id, servico_id, preco_centavos, atualizado_em) VALUES ('ana', 'botox', 100, '2026-12-01')",     # referência que não existe
        "INSERT INTO profissional_servico (profissional_id, servico_id, preco_centavos, atualizado_em) VALUES ('ana', 'limpeza_adulto', 100, '2026-12-01')",  # duplicado
        "INSERT INTO profissional_servico (profissional_id, servico_id, preco_centavos, atualizado_em) VALUES ('bia', 'clareamento', -1, '2026-12-01')",   # fora do permitido
        "INSERT INTO servico (id, tipo, publico, duracao_min, atualizado_em) VALUES ('x', 'x', 'idoso', 10, '2026-12-01')",                              # fora da lista
        "INSERT INTO servico (id, tipo, publico, duracao_min) VALUES ('y', 'y', 'adulto', 10)",                                                         # sem a data de atualização
    ):
        with pytest.raises(sqlite3.IntegrityError):
            con.execute(sql)


def test_qualidade_acusa_tabela_sem_as_restricoes(con) -> None:
    con.execute("CREATE TABLE avulsa (nome TEXT, servico_id TEXT)")
    assert conferir_restricoes(con) == [
        "avulsa: sem chave primária",
        "avulsa.nome: aceita vazio (falta NOT NULL)",
        "avulsa.servico_id: aceita vazio (falta NOT NULL)",
        "avulsa.servico_id: sem referência para a tabela de origem (falta a chave estrangeira)",
    ]


def test_alcance_acusa_atributo_declarado_sem_dado(con) -> None:
    tipos = dict(PACOTE.tipos)
    tipos["limpeza"] = replace(tipos["limpeza"], atributos=(*tipos["limpeza"].atributos, "garantia"))
    problemas = conferir_alcance(con, replace(PACOTE, tipos=tipos), HOJE)
    assert problemas == ["limpeza: atributo 'garantia' sem dado em servico/limpeza"]


def test_alcance_acusa_dado_que_a_ia_nao_alcanca(con) -> None:
    tipos = {k: v for k, v in PACOTE.tipos.items() if k != "clareamento"}
    tipos["limpeza"] = replace(tipos["limpeza"], atributos=("preco",))
    problemas = conferir_alcance(con, replace(PACOTE, tipos=tipos), HOJE)
    assert problemas == [
        "limpeza: 'duracao' existe em servico/limpeza e não está nos atributos do tipo; a IA não alcança",
        "limpeza: 'profissional' existe em servico/limpeza e não está nos atributos do tipo; a IA não alcança",
        "servico/clareamento existe no modelo e nenhum tipo de assunto aponta para ele; a IA não alcança",
    ]


def test_alcance_acusa_tipo_sem_endereco_e_endereco_que_nao_existe(con) -> None:
    tipos = dict(PACOTE.tipos)
    tipos["limpeza"] = replace(tipos["limpeza"], fonte="")
    tipos["clareamento"] = replace(tipos["clareamento"], fonte="servico/botox")
    problemas = conferir_alcance(con, replace(PACOTE, tipos=tipos), HOJE)
    assert "limpeza: tipo de assunto da IA sem endereço no modelo (fonte)" in problemas
    assert "clareamento: servico/botox não existe no modelo ou está sem dado" in problemas


def test_alcance_acusa_fato_em_dois_lugares_e_fato_sem_dono(con) -> None:
    con.execute("DROP VIEW fato")
    con.execute("""CREATE VIEW fato AS
        SELECT 'servico/limpeza' AS endereco, 'preco' AS atributo, 'ana' AS dono, 'adulto' AS contexto, '18000' AS valor, 'centavos' AS unidade,
               'tabela_a#1' AS origem, '2026-12-01' AS atualizado_em, NULL AS valido_ate, 0 AS destaque, 0 AS pessoal
        UNION ALL SELECT 'servico/limpeza', 'preco', 'ana', 'adulto', '17000', 'centavos', 'tabela_b#9', '2026-12-01', NULL, 0, 0
        UNION ALL SELECT 'servico/limpeza', 'duracao', '', 'adulto', '40', 'minutos', 'servico#x', '2026-12-01', NULL, 0, 0""")
    pacote = Pacote(tipos={"limpeza": TipoAssunto("limpeza", ("limpeza",), "ia", atributos=("preco", "duracao"), fonte="servico/limpeza")})
    problemas = conferir_alcance(con, pacote, HOJE)
    assert "servico/limpeza: 'preco' de ana (adulto) está em dois lugares: tabela_a#1, tabela_b#9" in problemas
    assert "servico/limpeza: 'duracao' sem dono (servico#x)" in problemas


def test_migracoes_rodam_em_ordem_e_uma_vez_so(tmp_path) -> None:
    pasta = tmp_path / "migrations"
    pasta.mkdir()
    (pasta / "0002_b.sql").write_text("INSERT INTO t VALUES (2);", encoding="utf-8")
    (pasta / "0001_a.sql").write_text("CREATE TABLE t (n INTEGER); INSERT INTO t VALUES (1);", encoding="utf-8")
    with abrir() as con:
        assert migrar(con, pasta) == ["0001_a.sql", "0002_b.sql"]
        assert migrar(con, pasta) == []
        (pasta / "0003_c.sql").write_text("INSERT INTO t VALUES (3);", encoding="utf-8")
        assert migrar(con, pasta) == ["0003_c.sql"]
        assert [n for (n,) in con.execute("SELECT n FROM t ORDER BY n")] == [1, 2, 3]


def test_dado008_pedido_sem_atributo_sai_com_os_destaques_do_banco_na_ordem(con) -> None:
    _, reg = pergunta(con, "me fala do clareamento")
    assert reg.orientacao["movimento"] == "answer"
    assert reg.orientacao["fatos"] == ["profissional_servico#ana/clareamento:preco", "servico#clareamento:duracao"]   # ordem definida com o cliente
    assert "profissional_servico#ana/clareamento:profissional" in reg.evidencias[0]["fora_do_pedido"]                 # o resto sai quando perguntado
    assert reg.lacunas == []


def test_dado009_destaque_e_restricao_do_banco(con) -> None:
    for ruim in (
        "INSERT INTO destaque (endereco, atributo, ordem, atualizado_em) VALUES ('servico/clareamento', 'preco', 3, '2026-12-30')",        # o mesmo item duas vezes
        "INSERT INTO destaque (endereco, atributo, ordem, atualizado_em) VALUES ('servico/clareamento', 'profissional', 1, '2026-12-30')",  # dois itens na mesma posição
        "INSERT INTO destaque (endereco, atributo, ordem, atualizado_em) VALUES ('servico/limpeza', 'preco', 0, '2026-12-30')",             # ordem fora do permitido
    ):
        with pytest.raises(sqlite3.IntegrityError):
            con.execute(ruim)


def test_dado010_preco_que_muda_com_o_contexto_vira_pergunta_e_a_resposta_filtra(con) -> None:
    fonte = fonte_do_banco(con, PACOTE, HOJE)
    c = Conversa("c1")
    reg = turno(c, "qual o preço da limpeza?", [Trecho("i1", "qual o preço da limpeza?", "pergunta")], PACOTE, fonte)
    assert reg.orientacao["movimento"] == "clarify" and reg.orientacao["opcoes"] == ["adulto", "infantil"]   # opções vêm da base
    assert reg.orientacao["fatos"] == [] and reg.lacunas == []
    reg = turno(c, "é para criança", [Trecho("i1", "é para criança", "informacao")], PACOTE, fonte)         # termo do pacote para "infantil"
    assert reg.orientacao["movimento"] == "answer" and fatos(reg) == ["profissional_servico#bia/limpeza_infantil:preco"]
    assert len(c.assuntos) == 1


def test_dado011_resposta_com_o_termo_do_assunto_segue_no_mesmo_assunto(con) -> None:
    fonte = fonte_do_banco(con, PACOTE, HOJE)
    c = Conversa("c1")
    turno(c, "qual o preço da limpeza?", [Trecho("i1", "qual o preço da limpeza?", "pergunta")], PACOTE, fonte)
    reg = turno(c, "da limpeza infantil", [Trecho("i1", "da limpeza infantil", "informacao")], PACOTE, fonte)
    assert reg.orientacao["movimento"] == "answer" and fatos(reg) == ["profissional_servico#bia/limpeza_infantil:preco"]
    assert len(c.assuntos) == 1 and [p.situacao for p in c.assuntos[0].pontas] == ["respondida"]            # um assunto, uma ponta: nada fica esperando para trás


def test_dado012_base_com_uma_resposta_so_nao_pergunta(con) -> None:
    _, reg = pergunta(con, "qual o preço do clareamento?")
    assert reg.orientacao["movimento"] == "answer" and fatos(reg) == ["profissional_servico#ana/clareamento:preco"]


def test_dado013_preco_que_muda_com_o_dono_vira_pergunta_e_a_resposta_filtra(con) -> None:
    fonte = fonte_do_banco(con, PACOTE, HOJE)
    c = Conversa("c1")
    reg = turno(c, "qual o preço da limpeza adulto?", [Trecho("i1", "qual o preço da limpeza adulto?", "pergunta")], PACOTE, fonte)
    assert reg.orientacao["movimento"] == "clarify" and reg.orientacao["opcoes"] == ["ana", "bia"]            # os donos vêm da base
    reg = turno(c, "com a bia", [Trecho("i1", "com a bia", "informacao")], PACOTE, fonte)
    assert reg.orientacao["movimento"] == "answer" and fatos(reg) == ["profissional_servico#bia/limpeza_adulto:preco"]
    assert len(c.assuntos) == 1


def test_dado014_fato_cujo_valor_e_o_proprio_dono_nao_vira_pergunta(con) -> None:
    _, reg = pergunta(con, "qual profissional faz a limpeza adulto?")
    assert reg.orientacao["movimento"] == "answer"                                                           # perguntar "com quem?" seria perguntar a resposta
    assert fatos(reg) == ["profissional_servico#ana/limpeza_adulto:profissional", "profissional_servico#bia/limpeza_adulto:profissional"]
