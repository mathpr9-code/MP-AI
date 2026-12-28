"""Em volta do redator: momento e verificação do texto (F8). TUR-006, SEC-012."""
from __future__ import annotations

from mp_agent.conversa import Fato, Orientacao
from mp_agent.redacao import ler_momento, verificar_redacao

F31 = Fato("f31", "horario", "a ceia começa às 20h", "eventos#1")


def test_tur006_redator_usa_fato_de_outro_assunto_e_reprova() -> None:
    o = Orientacao("answer", "A1", fatos=[F31], pergunta="check_de_fechamento")
    assert verificar_redacao(o, "Começa às 20h e custa 300. Mais alguma coisa?", {"f31", "f32"}) == ["R1: fato fora da orientação: ['f32']"]
    assert verificar_redacao(o, "Começa às 20h. Mais alguma coisa?", {"f31"}) == []


def test_numero_sem_fato_e_duas_perguntas_reprovam() -> None:
    o = Orientacao("answer", "A1", fatos=[F31], pergunta="check_de_fechamento")
    problemas = verificar_redacao(o, "Começa às 21h? Mais alguma coisa?", {"f31"}, {"f31": F31.texto})
    assert any(p.startswith("R2") for p in problemas) and any("mais de uma pergunta" in p for p in problemas)
    assert verificar_redacao(o, "Começa às 20h.", {"f31"}) == ["R3: a orientação abre uma pergunta e o texto não pergunta"]


def test_sec012_momento_com_sinal_em_codigo_vence_a_leitura() -> None:
    assert ler_momento("neutro", caixa_alta=True) == "irritacao"
    assert ler_momento("celebracao", repeticao=True) == "irritacao"
    assert ler_momento("fora_do_enum") == "neutro"
    assert ler_momento("pressa") == "pressa"
