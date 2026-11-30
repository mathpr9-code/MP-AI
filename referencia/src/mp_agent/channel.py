"""Regras de canal que o código calcula e o modelo só recebe prontas.

Implementa duas decisões da Etapa 0 ("Canal e regras externas"):

- Transferência e janela de 24 horas: quando a equipe volta e se, até lá,
  a janela de atendimento do WhatsApp (API oficial) já fechou. Se fechou, a
  equipe só consegue retomar por template aprovado.
- Expiração do estado: o que ainda vale quando o cliente volta dias depois.

Nada aqui chama LLM. O redator recebe o resultado como fato.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import Literal
from zoneinfo import ZoneInfo

Connection = Literal["api_oficial", "espelhamento"]
ReturnMode = Literal["resume", "offer_pending", "new_conversation"]


@dataclass(frozen=True)
class Calendar:
    """Horário em que há gente para assumir. Vem de docs/conversation/calendario.yaml.

    `hours` usa o dia da semana do Python: 0 = segunda ... 6 = domingo.
    Dia ausente do dicionário = sem atendimento humano.
    """

    tz: str
    hours: dict[int, tuple[time, time]]
    holidays: frozenset[date] = field(default_factory=frozenset)

    def is_open(self, moment: datetime) -> bool:
        local = moment.astimezone(ZoneInfo(self.tz))
        span = self.hours.get(local.weekday())
        if span is None or local.date() in self.holidays:
            return False
        return span[0] <= local.time() < span[1]

    def next_open(self, moment: datetime, max_days: int = 30) -> datetime:
        """Agora, se estiver aberto; senão, o início do próximo expediente."""
        if self.is_open(moment):
            return moment
        zone = ZoneInfo(self.tz)
        local = moment.astimezone(zone)
        for offset in range(max_days + 1):
            day = local.date() + timedelta(days=offset)
            span = self.hours.get(day.weekday())
            if span is None or day in self.holidays:
                continue
            start = datetime.combine(day, span[0], tzinfo=zone)
            if start > local:
                return start
        raise ValueError("calendário sem atendimento humano no período")


@dataclass(frozen=True)
class HandoffTiming:
    human_available_now: bool
    next_human_at: datetime
    window_expires_at: datetime | None  # None em espelhamento: não há janela técnica
    needs_reopen_template: bool          # agendar o template de retomada para next_human_at


def window_expires_at(last_customer_message: datetime, hours: int = 24) -> datetime:
    """A janela abre e reinicia a cada mensagem do cliente."""
    return last_customer_message + timedelta(hours=hours)


def plan_handoff(
    now: datetime,
    last_customer_message: datetime,
    calendar: Calendar,
    connection: Connection,
    window_hours: int = 24,
) -> HandoffTiming:
    """Fatos que entram no pacote de handoff e na mensagem de transferência."""
    next_human = calendar.next_open(now)
    available = next_human == now
    if connection == "espelhamento":
        return HandoffTiming(available, next_human, None, False)
    expires = window_expires_at(last_customer_message, window_hours)
    return HandoffTiming(available, next_human, expires, next_human >= expires)


def state_on_return(
    last_message: datetime,
    now: datetime,
    resume_up_to_hours: int = 24,
    offer_pending_up_to_days: int = 7,
) -> ReturnMode:
    """O que vale da conversa anterior. Prazos vêm de canal.yaml (expiracao_estado)."""
    elapsed = now - last_message
    if elapsed <= timedelta(hours=resume_up_to_hours):
        return "resume"
    if elapsed <= timedelta(days=offer_pending_up_to_days):
        return "offer_pending"
    return "new_conversation"
