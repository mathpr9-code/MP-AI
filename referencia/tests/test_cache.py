"""Cache de resposta (decisão de 30/12/2026): a fala aprovada é reaproveitada enquanto os fatos dela não mudam.

A chave é o que o código decidiu, nunca a semelhança do texto do cliente. Casos CACHE-001 a CACHE-008.
"""
from __future__ import annotations

from datetime import date

from mp_agent import Conversa, Trecho, turno
from mp_agent.cache import CacheDeResposta, chave, fala
from mp_agent.conversa import Fato, Orientacao
from mp_agent.dados import fonte_do_banco
from mp_agent.exemplo import PACOTE, abrir_exemplo

HOJE = date(2026, 12, 30)
VERSOES = {"prompt": "redator@7", "modelo": "modelo-a", "persona": "voz@3"}
F1 = Fato("f1", "horario", "<horário>", "tabela#1", atualizado_em="2026-12-01")


def resposta(*fatos: Fato, **campos) -> Orientacao:
    return Orientacao("answer", "A1", fatos=list(fatos or (F1,)), pergunta="check_de_fechamento", **campos)


class Redator:
    """Redator de teste: conta as chamadas e devolve uma fala que muda a cada uma."""

    def __init__(self) -> None:
        self.chamadas = 0

    def __call__(self, o: Orientacao) -> str:
        self.chamadas += 1
        return f"fala {self.chamadas}: " + " ".join(f.texto for f in o.fatos)


def pedir(cache: CacheDeResposta, redator: Redator, o: Orientacao, *, cliente: str = "cliente-a", momento: str = "neutro",
          versoes: dict | None = None, agora: float = 0.0, aprovar=lambda texto: True) -> tuple[str, str]:
    return fala(cache, o, redator, aprovar, cliente=cliente, momento=momento, versoes=versoes or VERSOES, agora=agora)


def test_cache001_a_mesma_pergunta_em_outra_conversa_nao_chama_o_redator() -> None:
    cache, redator = CacheDeResposta(), Redator()
    primeira = pedir(cache, redator, resposta())
    segunda = pedir(cache, redator, resposta())
    assert primeira == ("fala 1: <horário>", "redator") and segunda == ("fala 1: <horário>", "cache")
    assert redator.chamadas == 1 and (cache.acertos, cache.faltas) == (1, 1)


def test_cache002_fato_atualizado_muda_a_chave_e_a_fala_antiga_nao_e_servida() -> None:
    cache, redator = CacheDeResposta(), Redator()
    pedir(cache, redator, resposta())
    novo = Fato("f1", "horario", "<horário novo>", "tabela#1", atualizado_em="2026-12-30")
    assert pedir(cache, redator, resposta(novo)) == ("fala 2: <horário novo>", "redator")


def test_cache003_o_que_nao_pode_ser_reaproveitado_nao_tem_chave() -> None:
    pessoal = Fato("f9", "agendamento", "<seu horário marcado>", "agenda#1", atualizado_em="2026-12-30", pessoal=True)
    sem_chave = [
        resposta(repetida=True),                                                  # a segunda explicação tem de sair diferente
        resposta(nao_conferidas=["i1"]),                                          # a fala diz o que entendeu: depende da mensagem
        resposta(anunciar=["A2"]),                                                # anuncia outro assunto desta conversa
        resposta(pessoal),                                                        # dado pessoal
        Orientacao("announce_transfer", fatos=[F1], falta=["preco"], pergunta="confirmacao_transferencia"),   # resposta parcial
        Orientacao("clarify", "A1", opcoes=["adulto", "infantil"], pergunta="escolha"),
        Orientacao("check", "A1", pergunta="check_de_fechamento"),               # sem fato, não há o que guardar
    ]
    for o in sem_chave:
        assert chave(o, cliente="cliente-a", momento="neutro", versoes=VERSOES) is None, o
    cache, redator = CacheDeResposta(), Redator()
    pedir(cache, redator, resposta(repetida=True))
    pedir(cache, redator, resposta(repetida=True))
    assert redator.chamadas == 2 and (cache.acertos, cache.faltas) == (0, 0)      # fora do cache não conta como falta


def test_cache004_cliente_momento_e_versao_separam_as_entradas() -> None:
    cache, redator = CacheDeResposta(), Redator()
    pedir(cache, redator, resposta())
    assert pedir(cache, redator, resposta(), cliente="cliente-b")[1] == "redator"                       # nunca a fala de outro cliente
    assert pedir(cache, redator, resposta(), momento="pressa")[1] == "redator"                          # a fala muda com o momento
    assert pedir(cache, redator, resposta(), versoes={**VERSOES, "prompt": "redator@8"})[1] == "redator"   # prompt novo, fala nova
    assert pedir(cache, redator, resposta())[1] == "cache"


def test_cache005_entrada_vencida_nao_e_servida() -> None:
    cache, redator = CacheDeResposta(prazo_s=3600), Redator()
    pedir(cache, redator, resposta(), agora=0.0)
    assert pedir(cache, redator, resposta(), agora=3599.0)[1] == "cache"
    assert pedir(cache, redator, resposta(), agora=3601.0)[1] == "redator"       # o prazo é rede de segurança


def test_cache006_fala_reprovada_pelo_verificador_nao_e_guardada() -> None:
    cache, redator = CacheDeResposta(), Redator()
    assert pedir(cache, redator, resposta(), aprovar=lambda texto: False)[1] == "redator"
    assert pedir(cache, redator, resposta())[1] == "redator" and redator.chamadas == 2


def test_cache007_a_ordem_dos_fatos_faz_parte_da_chave() -> None:
    f2 = Fato("f2", "endereco", "<endereço>", "tabela#1", atualizado_em="2026-12-01")
    a = chave(resposta(F1, f2), cliente="c", momento="neutro", versoes=VERSOES)
    b = chave(resposta(f2, F1), cliente="c", momento="neutro", versoes=VERSOES)
    assert a and b and a != b                                                    # a orientação diz a ordem da fala


def test_cache008_com_o_banco_a_data_do_fato_invalida_o_cache() -> None:
    cache, redator = CacheDeResposta(), Redator()
    with abrir_exemplo() as con:
        fonte = fonte_do_banco(con, PACOTE, HOJE)

        def perguntar() -> tuple[str, str]:
            c = Conversa("nova")
            reg = turno(c, "qual a duração do clareamento?", [Trecho("i1", "qual a duração do clareamento?", "pergunta")], PACOTE, fonte)
            fatos = [f for f in fonte("clareamento", {}) if f.id in reg.orientacao["fatos"]]
            return pedir(cache, redator, Orientacao("answer", "A1", fatos=fatos, pergunta="check_de_fechamento"))

        assert perguntar() == ("fala 1: 60 min", "redator")
        assert perguntar() == ("fala 1: 60 min", "cache")                         # outro cliente, a mesma pergunta
        con.execute("UPDATE servico SET duracao_min = 75, atualizado_em = '2026-12-30' WHERE tipo = 'clareamento'")
        assert perguntar() == ("fala 2: 75 min", "redator")                       # o fato mudou: a fala antiga não sai mais


def test_cache009_a_marca_de_dado_pessoal_vem_da_visao_do_modelo() -> None:
    with abrir_exemplo() as con:
        fonte = fonte_do_banco(con, PACOTE, HOJE)
        assert not any(f.pessoal for f in fonte("clareamento", {}))               # no exemplo não há dado pessoal
        con.execute("DROP VIEW fato")
        con.execute("CREATE VIEW fato AS SELECT b.*, 0 AS destaque, 1 AS pessoal FROM fato_base b")
        fatos = fonte("clareamento", {})
        assert fatos and all(f.pessoal for f in fatos)
        assert chave(Orientacao("answer", "A1", fatos=fatos, pergunta="check_de_fechamento"), cliente="c", momento="neutro", versoes=VERSOES) is None
