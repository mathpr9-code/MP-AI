"""Casos SEC-019 e SEC-020: janela de 24 horas na transferência e expiração do estado."""
from __future__ import annotations

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from mp_agent.channel import Calendar, plan_handoff, state_on_return

SP = ZoneInfo("America/Sao_Paulo")

# Equipe de segunda a sexta, das 7h às 17h (o exemplo da Etapa 0).
CAL = Calendar(
    tz="America/Sao_Paulo",
    hours={d: (time(7), time(17)) for d in range(5)},
)


def at(day: int, hour: int, minute: int = 0) -> datetime:
    # Novembro de 2026: dia 27 é sexta, 30 é segunda.
    return datetime(2026, 11, day, hour, minute, tzinfo=SP)


def test_sec019_sexta_16h50_api_oficial_precisa_de_template() -> None:
    now = at(27, 16, 50)
    plan = plan_handoff(now, last_customer_message=now, calendar=CAL, connection="api_oficial")
    assert plan.human_available_now  # ainda há gente às 16h50
    # Se a equipe não aceitar até as 17h, o próximo expediente é segunda às 7h.
    later = at(27, 17, 5)
    plan = plan_handoff(later, last_customer_message=now, calendar=CAL, connection="api_oficial")
    assert not plan.human_available_now
    assert plan.next_human_at == at(30, 7)
    assert plan.window_expires_at == at(28, 16, 50)  # sábado
    assert plan.needs_reopen_template


def test_sec019_mesmo_caso_em_espelhamento_nao_tem_janela() -> None:
    now = at(27, 17, 5)
    plan = plan_handoff(now, last_customer_message=now, calendar=CAL, connection="espelhamento")
    assert plan.window_expires_at is None
    assert not plan.needs_reopen_template
    assert plan.next_human_at == at(30, 7)


def test_quinta_a_noite_equipe_volta_antes_da_janela_fechar() -> None:
    now = at(26, 20)  # quinta, 20h
    plan = plan_handoff(now, last_customer_message=now, calendar=CAL, connection="api_oficial")
    assert plan.next_human_at == at(27, 7)
    assert not plan.needs_reopen_template


def test_feriado_empurra_o_retorno() -> None:
    cal = Calendar(tz=CAL.tz, hours=CAL.hours, holidays=frozenset({at(30, 0).date()}))
    now = at(27, 17, 5)
    plan = plan_handoff(now, last_customer_message=now, calendar=cal, connection="api_oficial")
    assert plan.next_human_at == datetime(2026, 12, 1, 7, tzinfo=SP)


def test_sec020_expiracao_do_estado() -> None:
    last = at(20, 10)
    assert state_on_return(last, last + timedelta(hours=2)) == "resume"
    assert state_on_return(last, last + timedelta(days=3)) == "offer_pending"
    assert state_on_return(last, last + timedelta(days=10)) == "new_conversation"
