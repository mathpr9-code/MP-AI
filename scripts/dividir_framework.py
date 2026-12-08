"""Gera docs/partes/ a partir de docs/FRAMEWORK.md.

FRAMEWORK.md é o documento único e a fonte de verdade (é ele que o agente de
código lê inteiro). As partes existem só para leitura no GitHub. Não edite as
partes: edite o FRAMEWORK.md e rode

    python scripts/dividir_framework.py
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "FRAMEWORK.md"
OUT = ROOT / "docs" / "partes"

# (arquivo, títulos de nível 1 que entram nele, pelo começo do título)
PARTES = [
    ("00-como-usar-e-como-funciona.md", ["MP AI Platform", "Como usar", "Como funciona", "Ciclo de vida", "Sumário", "Como ler", "Mapa da arquitetura"]),
    ("01-fundamentos-e-casos-de-uso.md", ["Fundamentos", "Casos de uso"]),
    ("02-etapa-0.md", ["Etapa 0"]),
    ("03-entrada.md", ["1. Entrada"]),
    ("04-interpretar.md", ["2. Interpretar"]),
    ("05-investigar.md", ["3. Investigar"]),
    ("06-resolver.md", ["4. Resolver"]),
    ("07-esclarecer.md", ["5. Esclarecer"]),
    ("08-transferir-e-fechar.md", ["6. Transferir"]),
    ("09-fronteiras-maquina-de-estados-e-conduta.md", ["Fronteiras de verificação", "Decisão por sinais", "Máquina de estados da conversa", "Conduta conversacional"]),
    ("10-construcao-conversacional.md", ["Construção conversacional"]),
    ("11-construcao-e-stack.md", ["Construção de agentes", "Stack"]),
    ("12-onde-roda-e-deploy.md", ["Onde o agente roda", "Deploy"]),
    ("13-camada-de-controle.md", ["Camada de controle"]),
    ("14-medir-evals-e-otimizacao.md", ["Medir antes de escolher", "Evals", "Otimização"]),
    ("15-montagem-e-selecao.md", ["Matriz de montagem", "Seleção e composição", "Protocolo de construção"]),
    ("16-seguranca.md", ["Segurança"]),
    ("17-perguntas-fontes-e-origem.md", ["Perguntas em aberto", "Fontes", "Origem do conteúdo"]),
]

CABECALHO = (
    "> Parte do [framework MP-AI](../../README.md). Gerada de "
    "[`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.\n\n"
)


def secoes(texto: str) -> tuple[str, list[tuple[str, str]]]:
    """Separa o texto em (preâmbulo, [(título, bloco)]) pelos títulos # fora de bloco de código."""
    preambulo: list[str] = []
    blocos: list[tuple[str, list[str]]] = []
    dentro_de_codigo = False
    for linha in texto.split("\n"):
        if linha.lstrip().startswith("```"):
            dentro_de_codigo = not dentro_de_codigo
        if not dentro_de_codigo and re.match(r"^# \S", linha):
            blocos.append((linha[2:].strip(), [linha]))
        elif blocos:
            blocos[-1][1].append(linha)
        else:
            preambulo.append(linha)
    return "\n".join(preambulo), [(t, "\n".join(b)) for t, b in blocos]


def main() -> None:
    preambulo, blocos = secoes(SRC.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    for antigo in OUT.glob("*.md"):
        antigo.unlink()
    usados: set[str] = set()
    for i, (arquivo, prefixos) in enumerate(PARTES):
        partes = [b for t, b in blocos if any(t.startswith(p) for p in prefixos)]
        usados.update(t for t, _ in blocos if any(t.startswith(p) for p in prefixos))
        corpo = "\n\n".join(p.strip() for p in partes)
        if i == 0:
            corpo = preambulo.strip() + "\n\n" + corpo
        corpo = corpo.replace("](architecture/", "](../architecture/").replace("](modelos.md)", "](../modelos.md)").replace("](blocks/", "](../blocks/")
        (OUT / arquivo).write_text(CABECALHO + corpo.strip() + "\n", encoding="utf-8")
    faltando = [t for t, _ in blocos if t not in usados]
    if faltando:
        raise SystemExit(f"Títulos sem parte definida em PARTES: {faltando}")
    print(f"{len(PARTES)} partes geradas em {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
