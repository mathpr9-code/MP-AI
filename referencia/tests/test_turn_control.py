"""Casos TUR da máquina de estados da conversa, sem LLM."""
from __future__ import annotations

from mp_agent.turn_control import (
    ANY,
    Answer,
    ConversationState,
    OpenQuestion,
    apply_event,
    before_send,
    lookup_answer,
    resolve_deterministic,
    verify,
)
from mp_agent.turn_control import (
    Catalog,
    ExtractionProposal,
    PositionSchema,
    build_guidance,
    ler_momento,
    verify_extraction,
    verify_guidance,
)

TRANSICOES = {
    "aguardando_confirmacao": {
        "confirmou": "agendamento_confirmado",
        "negou": "coletando_horario",
        "perguntou": "aguardando_confirmacao",
    },
    "coletando_horario": {"informou_horario": "aguardando_confirmacao", "perguntou": "coletando_horario"},
    ANY: {"pediu_humano": "transferida"},
}
RESPOSTAS = {"preco_limpeza": ["f12"], "implante": ["f30"]}
ESCOPO = {"preco_limpeza", "implante", "convenio", "agendar"}


def aguardando() -> ConversationState:
    return ConversationState("aguardando_confirmacao", OpenQuestion("p7", "sim_nao", "confirmar_horario"))


def test_tur001_evento_fora_da_tabela_e_recusado() -> None:
    s = aguardando()
    assert not apply_event(s, "iniciou_agendamento", TRANSICOES)
    assert s.position == "aguardando_confirmacao"  # a posição não muda


def test_tur002_sim_com_pergunta_aberta_resolve_sem_extrator() -> None:
    s = aguardando()
    assert resolve_deterministic("Sim!", s) == "confirmou"
    assert apply_event(s, "confirmou", TRANSICOES) and s.position == "agendamento_confirmado"
    # sem pergunta aberta, "sim" não é resolvido por regra
    assert resolve_deterministic("sim", ConversationState("inicio")) is None


def test_opcao_numerada_resolve_sem_extrator() -> None:
    s = ConversationState("escolhendo", OpenQuestion("p3", "opcoes", "horario", ["9h", "10h", "11h"]))
    assert resolve_deterministic("2", s) == "escolheu:10h"
    assert resolve_deterministic("a segunda", s) == "escolheu:10h"
    assert resolve_deterministic("tem às 14h?", s) is None  # linguagem livre vai para o extrator


def test_tur003_sem_entrada_na_tabela_e_nao_sei() -> None:
    assert lookup_answer("convenio", RESPOSTAS, ESCOPO, aguardando()).conduct == "nao_sei"


def test_tur004_fora_da_lista_e_nao_sei() -> None:
    assert lookup_answer(None, RESPOSTAS, ESCOPO, aguardando()).conduct == "nao_sei"


def test_fora_do_negocio_e_fora_do_escopo() -> None:
    assert lookup_answer("politica", RESPOSTAS, ESCOPO, aguardando()).conduct == "fora_do_escopo"


def test_tur005_pergunta_no_meio_da_confirmacao_mantem_a_posicao() -> None:
    s = aguardando()
    assert apply_event(s, "perguntou", TRANSICOES)
    assert s.position == "aguardando_confirmacao" and s.open_question is not None
    assert lookup_answer("preco_limpeza", RESPOSTAS, ESCOPO, s).facts == {"f12"}


def test_mesma_intencao_ja_respondida_nao_repete() -> None:
    s = aguardando()
    s.last_answer = ("preco_limpeza", frozenset({"f12"}))
    assert lookup_answer("preco_limpeza", RESPOSTAS, ESCOPO, s).conduct == "transferir"


def test_tur006_fato_de_outra_intencao_reprova() -> None:
    ans = Answer("responder", "preco_limpeza", frozenset({"f12"}))
    assert verify(ans, {"f12"}) == []
    assert verify(ans, {"f12", "f30"}) == ["fato fora da entrada: ['f30']"]


def test_tur007_e_tur008_turno_obsoleto_e_humano() -> None:
    s = aguardando()
    assert before_send("m10", "m10", s) == "enviar"
    assert before_send("m10", "m11", s) == "refazer"
    s.human_active = True
    assert before_send("m10", "m10", s) == "descartar"


def test_pedido_de_humano_vale_em_qualquer_posicao() -> None:
    s = aguardando()
    assert apply_event(s, "pediu_humano", TRANSICOES) and s.position == "transferida"
    assert before_send("m1", "m1", s) == "descartar"


# --------------------------------------------------------------------------- orientação ao redator


def test_orientacao_leva_conteudo_e_so_os_fatos_da_entrada():
    from mp_agent.turn_control import Answer, build_guidance, verify_guidance

    state = ConversationState(position="coletando_dado", open_question=OpenQuestion(id="p4", kind="dado", about="produto"))
    answer = Answer(conduct="responder", intent="prazo_entrega", facts={"f12"})
    g = build_guidance(answer, state, needs={"dado": "produto", "por_que": "o orçamento depende do modelo"})
    assert g.movimento == "answer"
    assert g.precisa["por_que"]
    assert g.pendencia is state.open_question
    assert [f["fato_id"] for f in g.resposta_base] == ["f12"]
    assert verify_guidance(g, {"f12"}) == []
    assert verify_guidance(g, {"f12", "f20"})  # fato de outra entrada reprova (TUR-006)


# --------------------------------------------------------------------------- fronteiras F3 e F4


def _schema():
    from mp_agent.turn_control import PositionSchema

    return PositionSchema(
        position="coletando_dado",
        events=frozenset({"informou_dado", "perguntou", "pediu_humano", "fora_da_lista"}),
        intents=frozenset({"prazo_entrega", "preco"}),
        fields=frozenset({"cpf"}),
    )


def test_f3_envelope_invalido_nao_chama_o_modelo():
    from mp_agent.turn_control import Envelope, verify_envelope

    env = Envelope(ConversationState("inexistente"), "oi", "", _schema())
    problems = verify_envelope(env, frozenset({"coletando_dado"}))
    assert any("posição fora do enum" in p for p in problems)
    assert any("outra posição" in p for p in problems)


def test_f4_trecho_inventado_e_id_fora_do_catalogo_caem():
    import re
    from mp_agent.turn_control import Catalog, ExtractionProposal, verify_extraction

    cat = Catalog(option_ids=frozenset({"opt_9h"}), parsers={"cpf": re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")})
    prop = ExtractionProposal(event="informou_dado", fields={"cpf": "123.456.789-00"}, option_id="opt_22h",
                              evidence=["123.456.789-00", "estou irritado"])
    out, problems = verify_extraction(prop, "meu cpf é 123.456.789-00", _schema(), cat)
    assert out.option_id is None
    assert out.evidence == ["123.456.789-00"]
    assert out.fields["cpf"] == "123.456.789-00"
    assert any("trecho" in p for p in problems) and any("catálogo" in p for p in problems)


def test_f4_evento_fora_do_schema_vira_fora_da_lista():
    from mp_agent.turn_control import Catalog, ExtractionProposal, verify_extraction

    prop = ExtractionProposal(event="transferir", evidence=["quero cancelar"])
    out, problems = verify_extraction(prop, "quero cancelar", _schema(), Catalog())
    assert out.event == "fora_da_lista"
    assert problems


# --------------------------------------------------------------------------- leitura do momento (hospitalidade)


def _schema_momento() -> PositionSchema:
    return PositionSchema(position="aguardando_confirmacao", events=frozenset({"perguntou", "fora_da_lista"}), intents=frozenset({"preco_limpeza"}), fields=frozenset())


def test_momento_sem_evidencia_vira_neutro_e_nao_muda_o_evento() -> None:
    msg = "quanto custa a limpeza?"
    prop = ExtractionProposal(event="perguntou", intent="preco_limpeza", evidence=["quanto custa"], momento="irritacao", momento_evidence=["absurdo"])
    saida, problemas = verify_extraction(prop, msg, _schema_momento(), Catalog())
    assert saida.momento == "neutro" and saida.event == "perguntou"
    assert "momento sem evidência literal" in problemas


def test_momento_fora_do_enum_e_recusado() -> None:
    prop = ExtractionProposal(event="perguntou", evidence=["quanto custa"], momento="raiva", momento_evidence=["quanto custa"])
    saida, problemas = verify_extraction(prop, "quanto custa a limpeza?", _schema_momento(), Catalog())
    assert saida.momento == "neutro" and any("momento fora do enum" in p for p in problemas)


def test_momento_com_evidencia_passa() -> None:
    msg = "é um absurdo, quanto custa a limpeza?"
    prop = ExtractionProposal(event="perguntou", evidence=["quanto custa"], momento="irritacao", momento_evidence=["absurdo"])
    saida, problemas = verify_extraction(prop, msg, _schema_momento(), Catalog())
    assert saida.momento == "irritacao" and problemas == []


def test_sinal_de_irritacao_vence_leitura_divergente() -> None:
    assert ler_momento("satisfacao", repeticao=True) == "irritacao"
    assert ler_momento("neutro", caixa_alta=True) == "irritacao"
    assert ler_momento("duvida") == "duvida"
    assert ler_momento("inventado") == "neutro"


def test_orientacao_leva_momento_e_ajuste_e_continua_verificada() -> None:
    g = build_guidance(Answer("responder", "preco_limpeza", frozenset({"f12"})), aguardando(), momento="pressa")
    assert g.momento == "pressa" and g.ajuste.startswith("só o fato")
    assert verify_guidance(g, {"f12"}) == []
