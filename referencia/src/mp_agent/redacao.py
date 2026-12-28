"""Em volta do redator: leitura do momento e verificação do texto (F8). Só código.

O redator (modelo) recebe a `Orientacao` montada em `conversa.decidir()` — conteúdo, nunca frase —
e devolve o texto mais os ids dos fatos que usou. Aqui se confere que o texto não saiu da orientação.
"""
from __future__ import annotations

import re

from .conversa import Orientacao

# --------------------------------------------------------------------------- leitura do momento
# Seção "Hospitalidade conversacional" do framework: o extrator lê o momento com evidência
# literal; o código soma os sinais, escolhe o ajuste e o entrega ao redator. O momento não
# muda posição nem transfere.

AJUSTES: dict[str, str] = {
    "neutro": "o piso, na voz do cliente",
    "pressa": "só o fato, numa mensagem; sem saudação longa, sem oferta, sem pergunta extra",
    "duvida": "primeiro o que decide a escolha; opções em tópicos curtos; uma pergunta para ajudar a escolher",
    "irritacao": "reconhece sem se defender e diz o que acontece agora; sem floreio, entusiasmo nem tom triste; menos persona",
    "celebracao": "reconhece a ocasião uma vez, numa frase; registra; o que depende da equipe vai sem promessa",
    "satisfacao": "fecho de uma linha; não reabre assunto",
    "delicado": "empatia curta, sem drama, e o fato",
}
MOMENTOS = frozenset(AJUSTES)


def ler_momento(proposto: str, *, caixa_alta: bool = False, repeticao: bool = False) -> str:
    """Soma a leitura do extrator aos sinais em código (regra 14).

    ``caixa_alta`` e ``repeticao`` (segunda menção ao mesmo assunto, vinda do estado) são
    sinais de irritação. Sinal presente e leitura diferente é faixa ambígua: vale o caminho
    seguro, que é tratar como irritação (menos persona, mais solução).
    """
    if proposto not in MOMENTOS:
        proposto = "neutro"
    if (caixa_alta or repeticao) and proposto != "irritacao":
        return "irritacao"
    return proposto


# --------------------------------------------------------------------------- F8: o texto do redator

_NUMERO = re.compile(r"\d+(?:[.,:]\d+)?")


def verificar_redacao(o: Orientacao, texto: str, fatos_usados: set[str], textos_dos_fatos: dict[str, str] | None = None) -> list[str]:
    """F8. Devolve os motivos de reprovação; lista vazia é aprovado.

    R1 fatos usados dentro da orientação; R2 todo número do texto existe em algum fato usado;
    R3 no máximo uma pergunta, e presente quando a orientação abre uma; R4 resposta usa fato.
    """
    problemas: list[str] = []
    permitidos = o.fatos_permitidos()
    extra = fatos_usados - permitidos
    if extra:
        problemas.append(f"R1: fato fora da orientação: {sorted(extra)}")
    if o.movimento == "answer" and permitidos and not (fatos_usados & permitidos):
        problemas.append("R4: a resposta não usa nenhum fato da orientação")
    if textos_dos_fatos:
        no_fato = " ".join(textos_dos_fatos.get(f, "") for f in fatos_usados)
        soltos = [n for n in _NUMERO.findall(texto) if n not in no_fato]
        if soltos:
            problemas.append(f"R2: número sem fato: {soltos}")
    perguntas = texto.count("?")
    if perguntas > 1:
        problemas.append("R3: mais de uma pergunta")
    if o.pergunta and perguntas == 0:
        problemas.append("R3: a orientação abre uma pergunta e o texto não pergunta")
    return problemas
