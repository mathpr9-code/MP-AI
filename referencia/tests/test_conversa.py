"""Casos do gerenciamento da conversa por assuntos (CONV-001 a CONV-012), sem modelo.

A tradução (saída do extrator) é dada em cada caso. O pacote é de um negócio fictício.
"""
from __future__ import annotations

import pytest

from mp_agent.conversa import (
    Apontamento,
    Assunto,
    Conversa,
    Expectativa,
    Fato,
    Pacote,
    Ponta,
    TipoAssunto,
    TipoPergunta,
    Trecho,
    aplicar_decisao,
    carregar_contexto,
    enviar_fora_do_turno,
    rastro,
    turno,
    verificar_traducao,
)

# --------------------------------------------------------------------------- pacote fictício

PACOTE = Pacote(
    tipos={
        "ceia_natal": TipoAssunto("ceia_natal", ("ceia de natal", "ceia"), "ia", atributos=("horario", "valor", "vegetariana")),
        "informacoes_unidade": TipoAssunto("informacoes_unidade", ("informações sobre", "informacoes sobre", "saber sobre"), "ia",
                                           atributos=("reserva", "espaco_reservado", "rodizio", "cardapio")),
        "cancelamento": TipoAssunto("cancelamento", ("cancelar", "cancelamento"), "equipe", acao="transferir"),
    },
    ocasioes={"lua_de_mel": ("lua de mel",)},
    chaves={"morumbi": ("morumbi",), "gramado": ("gramado",)},
    formas_conferidas={
        "check_de_fechamento": {"nada_mais": ("ok", "só isso", "blz", "obrigado"), "faltou_algo": ("faltou",)},
        "confirmacao_transferencia": {"aceitou": ("ok", "pode ser", "sim"), "recusou": ("não", "nao")},
    },
)

FATOS = {
    ("ceia_natal", "morumbi"): [
        Fato("f31", "horario", "<horário da ceia>", "eventos#1"),
        Fato("f32", "valor", "<valor por pessoa>", "eventos#1"),
        Fato("f33", "vegetariana", "<opção vegetariana>", "eventos#1", ("restricao_alimentar",)),  # só quando pedido
    ],
    ("informacoes_unidade", "gramado"): [
        Fato("f40", "reserva", "<como reservar>", "unidades#2", destaque=1),       # destaques definidos com o cliente
        Fato("f41", "espaco_reservado", "<espaço a dois>", "unidades#2", ("lua_de_mel",), destaque=2),
        Fato("f42", "rodizio", "<rodízio>", "unidades#2", destaque=3),
        Fato("f43", "cardapio", "<cardápio>", "unidades#2"),
    ],
}


def fonte(tipo: str, chaves: dict[str, str]) -> list[Fato]:
    return list(FATOS.get((tipo, next(iter(chaves), "")), []))


def nova() -> Conversa:
    return Conversa("c1")


def t(id_: str, texto: str, ato: str, *mencoes: str) -> Trecho:
    return Trecho(id_, texto, ato, list(mencoes))


# --------------------------------------------------------------------------- casos


def test_conv001_um_assunto_responde_so_o_atributo_pedido() -> None:
    c = nova()
    reg = turno(c, "qual o horário da ceia de natal no morumbi?", [t("i1", "qual o horário da ceia de natal no morumbi?", "pergunta", "horário", "ceia de natal")], PACOTE, fonte)
    assert reg.orientacao["movimento"] == "answer" and reg.orientacao["fatos"] == ["f31"]
    assert reg.evidencias[0]["fora_do_pedido"] == ["f32", "f33"]  # filtrado, não despejado
    assert c.assunto("A1").fatos_ditos == ["f31"] and c.expectativa.tipo == "check_de_fechamento"


def ate_conv002_dois_assuntos_na_mesma_mensagem() -> Conversa:
    c = nova()
    msg = "Queria saber sobre a ceia de natal no Morumbi e meu filho gostaria de informações sobre gramado por que ele vai para lá em lua de mel."
    reg = turno(c, msg, [
        t("i1", "Queria saber sobre a ceia de natal no Morumbi", "pedido", "ceia de natal", "Morumbi"),
        t("i2", "meu filho gostaria de informações sobre gramado", "pedido", "meu filho", "gramado"),
        t("i3", "ele vai para lá em lua de mel", "informacao", "lua de mel"),
    ], PACOTE, fonte)
    assert reg.verificacao_traducao == []
    a1, a2 = c.assunto("A1"), c.assunto("A2")
    assert (a1.tipo, a1.situacao) == ("ceia_natal", "ativo")
    assert (a2.tipo, a2.situacao, a2.para, a2.ocasiao) == ("informacoes_unidade", "aberto", "meu filho", "lua_de_mel")
    assert reg.orientacao["movimento"] == "answer" and reg.orientacao["assunto"] == "A1"
    assert reg.orientacao["anunciar"] == ["A2"]                       # anuncia; não responde os dois de uma vez
    assert a2.pontas[0].situacao == "aberta" and a2.pontas[0].fatos == ["f40", "f41", "f42"]   # pedido amplo: os destaques, não uma pergunta
    assert sorted(a1.fatos_ditos) == ["f31", "f32"]                    # f33 é marcado para um contexto: só sai quando pedido
    return c


def ate_conv003_duvida_no_meio_fica_no_assunto_ativo_e_nao_fecha() -> Conversa:
    c = ate_conv002_dois_assuntos_na_mesma_mensagem()
    reg = turno(c, "blz obgd, e tem opção vegetariana?", [
        t("i1", "blz", "confirmacao"), t("i2", "obgd", "agradecimento"),
        t("i3", "tem opção vegetariana?", "pergunta", "opção vegetariana"),
    ], PACOTE, fonte, apontamentos=[Apontamento("i3", "A1")])
    ligs = {lig["trecho"]: lig for lig in reg.ligacoes}
    assert ligs["i1"]["conferida"] and ligs["i1"]["resposta"] == "nada_mais"   # forma conferida
    assert ligs["i2"]["classe"] == "nenhum"                                      # "obgd" sem forma: gravado, sem efeito
    assert not ligs["i3"]["conferida"]                                            # apontamento do modelo, sem âncora
    assert reg.orientacao["efeito"] == "manter"                                   # A5: pergunta no mesmo turno vence o fecho
    assert c.assunto("A1").situacao == "ativo" and c.assunto("A2").situacao == "aberto"
    assert reg.orientacao["movimento"] == "answer" and reg.orientacao["fatos"] == ["f33"]
    assert reg.orientacao["nao_conferidas"] == ["i3"]                             # a resposta diz o que entendeu
    return c


def ate_conv004_fecha_o_primeiro_e_responde_o_segundo_com_os_destaques() -> Conversa:
    c = ate_conv003_duvida_no_meio_fica_no_assunto_ativo_e_nao_fecha()
    reg = turno(c, "só isso", [t("i1", "só isso", "confirmacao")], PACOTE, fonte)
    assert reg.orientacao["efeito"] == "fechar_assunto" and c.assunto("A1").situacao == "resolvido"
    assert reg.orientacao["movimento"] == "answer" and reg.orientacao["assunto"] == "A2"
    assert reg.orientacao["fatos"] == ["f40", "f41", "f42"]                       # o que esperou a vez é respondido; o cardápio fica para quando perguntarem
    assert c.expectativa.tipo == "check_de_fechamento" and c.assunto("A2").situacao == "ativo"
    return c


def ate_conv005_o_que_ficou_fora_dos_destaques_sai_quando_perguntado() -> Conversa:
    c = ate_conv004_fecha_o_primeiro_e_responde_o_segundo_com_os_destaques()
    reg = turno(c, "ele quer saber do cardápio de gramado", [t("i1", "ele quer saber do cardápio de gramado", "pedido", "cardápio", "gramado")], PACOTE, fonte, apontamentos=[Apontamento("i1", "A2")])
    assert reg.orientacao["movimento"] == "answer" and reg.orientacao["fatos"] == ["f43"]
    return c


def test_conv006_encerra_quando_nada_fica_aberto() -> None:
    c = ate_conv005_o_que_ficou_fora_dos_destaques_sai_quando_perguntado()
    reg = turno(c, "ok obrigado", [t("i1", "ok", "confirmacao"), t("i2", "obrigado", "agradecimento")], PACOTE, fonte)
    assert reg.orientacao["movimento"] == "close"                                 # nada para a equipe: não transfere
    assert all(a.situacao == "resolvido" for a in c.assuntos)


def test_conv007_fora_do_escopo_espera_o_fim_e_transfere_so_com_aceite() -> None:
    c = nova()
    r1 = turno(c, "quero cancelar minha reserva e saber o horário da ceia no morumbi", [
        t("i1", "quero cancelar minha reserva", "pedido", "cancelar"),
        t("i2", "saber o horário da ceia no morumbi", "pedido", "horário", "ceia"),
    ], PACOTE, fonte)
    assert c.assunto("A1").situacao == "para_equipe" and r1.orientacao["movimento"] == "answer" and r1.orientacao["assunto"] == "A2"
    r2 = turno(c, "ok", [t("i1", "ok", "confirmacao")], PACOTE, fonte)
    assert r2.orientacao["movimento"] == "announce_transfer" and r2.orientacao["anunciar"] == ["A1"]
    assert c.expectativa.tipo == "confirmacao_transferencia" and c.dono == "agente"
    r3 = turno(c, "ok", [t("i1", "ok", "confirmacao")], PACOTE, fonte)
    assert r3.orientacao["movimento"] == "transfer" and c.dono == "humano"
    # a mesma palavra ("ok") teve dois efeitos, decididos pela expectativa aberta, não pela palavra


def test_conv008_lacuna_de_cobertura_vira_alerta_e_assunto_para_equipe() -> None:
    c = nova()
    reg = turno(c, "vocês fazem festa infantil?", [t("i1", "vocês fazem festa infantil?", "pergunta", "festa infantil")], PACOTE, fonte, apontamentos=[Apontamento("i1", None)])
    assert reg.lacunas == [{"turno": "t1", "trecho": "vocês fazem festa infantil?", "motivo": "sem_tipo", "assunto": "A1"}]
    assert c.assunto("A1").situacao == "para_equipe" and reg.orientacao["movimento"] == "announce_transfer"


def test_conv009_marca_nao_conferida_nunca_fecha_nem_transfere() -> None:
    c = nova()
    turno(c, "valor da ceia no morumbi", [t("i1", "valor da ceia no morumbi", "pedido", "valor", "ceia")], PACOTE, fonte)
    # o modelo aponta "nada_mais" para "tamo junto", que não é forma conferida
    reg = turno(c, "tamo junto", [t("i1", "tamo junto", "confirmacao")], PACOTE, fonte, apontamentos=[Apontamento("i1", "E1", "nada_mais")])
    assert reg.ligacoes[0]["conferida"] is False and reg.orientacao["efeito"] is None
    assert c.assunto("A1").situacao == "ativo" and reg.orientacao["movimento"] == "say_understood"
    # e na transferência: apontamento "aceitou" sem forma não transfere
    c2 = nova()
    turno(c2, "quero cancelar", [t("i1", "quero cancelar", "pedido", "cancelar")], PACOTE, fonte)
    reg2 = turno(c2, "tamo junto", [t("i1", "tamo junto", "confirmacao")], PACOTE, fonte, apontamentos=[Apontamento("i1", "E1", "aceitou")])
    assert reg2.orientacao["movimento"] != "transfer" and c2.dono == "agente"


def test_conv010_mensagem_de_pessoa_ou_proativa_tambem_grava_expectativa() -> None:
    c = nova()
    turno(c, "valor da ceia no morumbi", [t("i1", "valor da ceia no morumbi", "pedido", "valor", "ceia")], PACOTE, fonte)
    enviar_fora_do_turno(c, "Posso te passar para a equipe de eventos?", "humano", PACOTE.perguntas["confirmacao_transferencia"])
    ctx = carregar_contexto(c, PACOTE)
    assert ctx.expectativa.tipo == "confirmacao_transferencia" and ctx.ultima_fala.startswith("Posso te passar")
    # conversa com dono humano não é processada
    c.dono = "humano"
    assert carregar_contexto(c, PACOTE).problemas == ("dono da conversa não é o agente",)


def test_conv011_versao_antiga_nao_grava() -> None:
    c = nova()
    reg = turno(c, "valor da ceia no morumbi", [t("i1", "valor da ceia no morumbi", "pedido", "valor", "ceia")], PACOTE, fonte)
    from mp_agent.conversa import Orientacao
    assert aplicar_decisao(c, Orientacao("close"), "x", "t9", versao_esperada=0) == ["F5: versão do estado mudou durante o turno"]
    assert c.ultima_fala == reg.enviado


def test_conv012_replay_do_registro_reconstroi_o_mesmo_estado() -> None:
    a = ate_conv005_o_que_ficou_fora_dos_destaques_sai_quando_perguntado()
    b = nova()
    for reg in a.turnos:
        turno(b, reg.mensagem, [Trecho(**x) for x in reg.traducao], PACOTE, fonte,
              apontamentos=[Apontamento(lig["trecho"], lig["alvo"], lig["resposta"]) for lig in reg.ligacoes if not lig["conferida"]])
    assert [r.estado_depois for r in a.turnos] == [r.estado_depois for r in b.turnos]


def test_f4_trecho_inventado_cai_e_cobertura_reprova() -> None:
    aceitos, problemas = verificar_traducao([t("i1", "horário da ceia", "pergunta"), t("i2", "frase que não existe", "pedido")], "qual o horário da ceia e o estacionamento?")
    assert [x.id for x in aceitos] == ["i1"]
    assert any("não existe" in p for p in problemas) and any("estacionamento" in p for p in problemas)


def test_catalogo_recusa_pergunta_de_duplo_sentido() -> None:
    with pytest.raises(ValueError):
        TipoPergunta("ruim", {"ok": "transferir", "não": "transferir"})


def test_rastro_le_o_turno_inteiro() -> None:
    c = ate_conv003_duvida_no_meio_fica_no_assunto_ativo_e_nao_fecha()
    texto = "\n\n".join(rastro(r) for r in c.turnos)
    assert "NÃO CONFERIDA" in texto and "esperava: check_de_fechamento" in texto and "efeito manter" in texto


def test_conv002_dois_assuntos_na_mesma_mensagem() -> None:
    ate_conv002_dois_assuntos_na_mesma_mensagem()


def test_conv003_duvida_no_meio_fica_no_assunto_ativo_e_nao_fecha() -> None:
    ate_conv003_duvida_no_meio_fica_no_assunto_ativo_e_nao_fecha()


def test_conv004_fecha_o_primeiro_e_responde_o_segundo_com_os_destaques() -> None:
    ate_conv004_fecha_o_primeiro_e_responde_o_segundo_com_os_destaques()


def test_conv005_o_que_ficou_fora_dos_destaques_sai_quando_perguntado() -> None:
    ate_conv005_o_que_ficou_fora_dos_destaques_sai_quando_perguntado()


# --------------------------------------------------------------------------- casos TUR do framework, no modelo novo


def test_tur001_resposta_fora_do_admitido_e_recusada_e_nada_muda() -> None:
    c = nova()
    turno(c, "valor da ceia no morumbi", [t("i1", "valor da ceia no morumbi", "pedido", "valor", "ceia")], PACOTE, fonte)
    reg = turno(c, "tamo junto", [t("i1", "tamo junto", "confirmacao")], PACOTE, fonte, apontamentos=[Apontamento("i1", "E1", "aceitou")])
    assert reg.verificacao_ligacao == ["i1: resposta não admitida: aceitou"]
    assert c.assunto("A1").situacao == "ativo" and c.dono == "agente"


def test_tur002_forma_conferida_resolve_sem_apontamento_do_modelo() -> None:
    c = nova()
    turno(c, "valor da ceia no morumbi", [t("i1", "valor da ceia no morumbi", "pedido", "valor", "ceia")], PACOTE, fonte)
    reg = turno(c, "só isso", [t("i1", "só isso", "confirmacao")], PACOTE, fonte)      # sem apontamentos
    assert reg.ligacoes[0]["ancora"] == "forma:so isso" and c.assunto("A1").situacao == "resolvido"


def com_pergunta_de_escolha() -> Conversa:
    """Estado montado à mão: uma pergunta de escolha aberta, com as opções na ordem em que foram enviadas."""
    c = nova()
    opcoes = ["reserva", "espaco_reservado", "rodizio"]
    c.assuntos.append(Assunto("A1", "informacoes_unidade", ["informações sobre gramado"], "aguardando_cliente", chaves={"gramado": "gramado"},
                              pontas=[Ponta("P1", None, "a_esclarecer", opcoes=opcoes)]))
    c.ultima_fala = "<reserva, espaço reservado ou rodízio?>"
    c.expectativa = Expectativa("E1", "escolha", "A1", c.ultima_fala, {op: "abrir_ponta" for op in opcoes}, "t0")
    return c


def test_tur002b_opcao_numerada_e_ordinal_sao_ancora() -> None:
    c = com_pergunta_de_escolha()
    reg = turno(c, "a segunda", [t("i1", "a segunda", "informacao")], PACOTE, fonte)
    assert reg.ligacoes[0]["resposta"] == "espaco_reservado" and "espaco_reservado" in c.assunto("A1").chaves   # a escolha vira contexto do assunto
    c = com_pergunta_de_escolha()
    reg = turno(c, "3", [t("i1", "3", "informacao")], PACOTE, fonte)
    assert reg.ligacoes[0]["resposta"] == "rodizio"


def test_tur003_e_tur004_assunto_sem_dado_vira_lacuna_e_nao_responde_vizinho() -> None:
    c = nova()
    reg = turno(c, "qual o valor da ceia em gramado?", [t("i1", "qual o valor da ceia em gramado?", "pergunta", "valor", "ceia")], PACOTE, fonte)
    assert reg.lacunas[0]["motivo"] == "sem_dado" and reg.orientacao["fatos"] == []   # nada do Morumbi vaza para Gramado
    assert c.assunto("A1").situacao == "para_equipe" and reg.orientacao["movimento"] == "announce_transfer"


def test_tur005_pergunta_no_meio_de_uma_confirmacao_mantem_a_confirmacao() -> None:
    c = nova()
    turno(c, "quero cancelar", [t("i1", "quero cancelar", "pedido", "cancelar")], PACOTE, fonte)   # já anuncia a transferência
    assert c.expectativa.tipo == "confirmacao_transferencia"
    reg = turno(c, "tamo junto", [t("i1", "tamo junto", "confirmacao")], PACOTE, fonte)           # sem forma: pergunta de novo, a expectativa fica
    assert reg.orientacao["movimento"] == "ask_which" and c.expectativa.tipo == "confirmacao_transferencia"
    reg = turno(c, "antes, qual o valor da ceia no morumbi?", [t("i1", "antes, qual o valor da ceia no morumbi?", "pergunta", "valor", "ceia")], PACOTE, fonte)
    assert reg.orientacao["movimento"] == "answer" and c.assunto("A1").situacao == "para_equipe" and c.dono == "agente"
    reg = turno(c, "ok", [t("i1", "ok", "confirmacao")], PACOTE, fonte)                            # fecha a ceia; volta a anunciar
    assert reg.orientacao["movimento"] == "announce_transfer"


def test_tur007_mensagem_nova_durante_o_turno_descarta() -> None:
    c = nova()
    turno(c, "valor da ceia no morumbi", [t("i1", "valor da ceia no morumbi", "pedido", "valor", "ceia")], PACOTE, fonte, mensagem_id="m1")
    from mp_agent.conversa import Orientacao
    c.ultima_mensagem_id = "m2"                                                       # chegou outra mensagem
    assert aplicar_decisao(c, Orientacao("close"), "x", "t2", versao_esperada=c.versao, mensagem_id="m1") == ["F9: mensagem nova chegou; turno obsoleto, refazer"]


def test_tur008_humano_assumiu_antes_do_envio() -> None:
    c = nova()
    turno(c, "valor da ceia no morumbi", [t("i1", "valor da ceia no morumbi", "pedido", "valor", "ceia")], PACOTE, fonte)
    from mp_agent.conversa import Orientacao
    c.dono = "humano"
    assert aplicar_decisao(c, Orientacao("close"), "x", "t2", versao_esperada=c.versao) == ["F9: humano assumiu; nenhuma mensagem do agente"]
