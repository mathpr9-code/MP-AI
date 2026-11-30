"""Casos TUR do controle do turno, sem LLM."""
from __future__ import annotations

from mp_agent.turn_control import DialogRecord, Request, before_send, build_plan, check_relevance

ESCOPO = {"preco_limpeza", "convenio", "implante", "agendar"}


def conducts(plan):
    return {i.request_id: i.conduct for i in plan.items}


def test_tur001_duas_perguntas_viram_dois_itens() -> None:
    reqs = [Request("q1", "pergunta", "preco_limpeza"), Request("q2", "pergunta", "convenio")]
    plan = build_plan(reqs, DialogRecord(), {"preco_limpeza": ["f1"], "convenio": ["f2"]}, ESCOPO)
    assert conducts(plan) == {"q1": "responder", "q2": "responder"}
    # o texto que só respondeu a primeira é reprovado
    assert check_relevance(plan, {"f1"}) == ["pedido q2 sem resposta"]
    assert check_relevance(plan, {"f1", "f2"}) == []


def test_tur002_sem_fato_vira_nao_sei_e_nao_responde_vizinho() -> None:
    reqs = [Request("q1", "pergunta", "implante")]
    plan = build_plan(reqs, DialogRecord(), {"preco_limpeza": ["f1"]}, ESCOPO)
    assert conducts(plan) == {"q1": "nao_sei"}
    # falar do preço da limpeza no lugar do implante é assunto fora do plano
    assert check_relevance(plan, {"f1"}) == ["fora do plano: ['f1']"]


def test_pergunta_fora_do_negocio_e_fora_do_escopo() -> None:
    plan = build_plan([Request("q1", "pergunta", "politica")], DialogRecord(), {}, ESCOPO)
    assert conducts(plan) == {"q1": "fora_do_escopo"}


def test_tur003_pergunta_repetida_nao_repete_resposta() -> None:
    record = DialogRecord(answered={"q1": ["f1"]}, facts_said={"f1"})
    again = [Request("q2", "pergunta", "preco_limpeza", retakes="q1")]
    plan = build_plan(again, record, {"preco_limpeza": ["f1"]}, ESCOPO)
    assert conducts(plan) == {"q2": "transferir"}  # sem outro fato, transfere
    plan = build_plan(again, record, {"preco_limpeza": ["f1", "f9"]}, ESCOPO)
    assert plan.items[0].facts == ["f9"]  # com outro fato, reformula
    assert check_relevance(plan, {"f1", "f9"}) != []  # repetir f1 reprova


def test_tur004_e_tur005_turno_obsoleto_e_humano_ativo() -> None:
    assert before_send("m10", "m10", human_active=False) == "enviar"
    assert before_send("m10", "m11", human_active=False) == "refazer"
    assert before_send("m10", "m10", human_active=True) == "descartar"


def test_tur006_assunto_fora_do_plano_reprova() -> None:
    plan = build_plan([Request("q1", "pergunta", "convenio")], DialogRecord(), {"convenio": ["f2"]}, ESCOPO)
    assert check_relevance(plan, {"f2", "oferta_clareamento"}) == ["fora do plano: ['oferta_clareamento']"]


def test_tur007_agradecimento_encerra_sem_conteudo() -> None:
    plan = build_plan([Request("q1", "agradecimento", "obrigado")], DialogRecord(), {}, ESCOPO)
    assert conducts(plan) == {"q1": "encerrar"}
    assert check_relevance(plan, set()) == []


def test_tur008_pedido_aberto_do_turno_anterior_nao_some() -> None:
    record = DialogRecord(open_requests=[Request("q4", "pergunta", "convenio")])
    plan = build_plan([Request("q5", "pedido", "agendar")], record, {"convenio": ["f2"], "agendar": ["f3"]},
                      ESCOPO, missing_field={"agendar": "data"})
    assert conducts(plan) == {"q5": "esclarecer", "q4": "responder"}
