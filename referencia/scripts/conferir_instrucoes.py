"""T4 — confere as instruções do agente de código em três camadas.

Camada 1 (carrega sempre): CLAUDE.md com `@AGENTS.md` na primeira linha, o AGENTS.md importado
e as regras de `.claude/rules/` sem `paths:`. Camada 2: `.claude/rules/<tema>.md` com `paths:`.
Camada 3 (registro): plano ativo, planos, decisões, histórico e pendências, citados no mapa
"Onde está cada coisa" do AGENTS.md, sem `@`.

Uso:
  python scripts/conferir_instrucoes.py [raiz]
      confere a estrutura; código 1 se houver problema.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

LIMITE_LINHAS = 200
MAX_SALTOS = 4
_IMPORT = re.compile(r"(?:^|\s)@([\w.~/-]+\.(?:md|json|ya?ml|txt))\b")
_CRASE = re.compile(r"`[^`]*`")
_CAMINHO = re.compile(r"`([\w.~/-]+(?:/|\.[a-z]{2,5}))`")


def _texto_sem_codigo(texto: str) -> str:
    linhas, em_bloco = [], False
    for linha in texto.splitlines():
        if linha.lstrip().startswith("```"):
            em_bloco = not em_bloco
            continue
        linhas.append("" if em_bloco else _CRASE.sub("", linha))
    return "\n".join(linhas)


def imports(arquivo: Path) -> list[Path]:
    """Arquivos que `arquivo` importa com @caminho (fora de crase e de bloco de código)."""
    texto = _texto_sem_codigo(arquivo.read_text(encoding="utf-8"))
    return [(arquivo.parent / m).resolve() for m in _IMPORT.findall(texto)]


def tem_paths(regra: Path) -> bool:
    linhas = regra.read_text(encoding="utf-8").splitlines()
    if not linhas or linhas[0].strip() != "---":
        return False
    for linha in linhas[1:]:
        if linha.strip() == "---":
            return False
        if linha.startswith("paths:"):
            return True
    return False


def carga_sempre(raiz: Path) -> tuple[dict[Path, int], list[str]]:
    """Arquivos que carregam em toda sessão, com as linhas de cada um, e os imports quebrados."""
    problemas: list[str] = []
    vistos: dict[Path, int] = {}
    fila = [(raiz / "CLAUDE.md", 0)]
    fila += [(r, 0) for r in sorted((raiz / ".claude" / "rules").glob("**/*.md")) if not tem_paths(r)]
    while fila:
        arq, salto = fila.pop(0)
        arq = arq.resolve()
        if arq in vistos:
            continue
        if not arq.exists():
            problemas.append(f"import quebrado: {arq.relative_to(raiz.resolve()) if arq.is_relative_to(raiz.resolve()) else arq}")
            continue
        vistos[arq] = len(arq.read_text(encoding="utf-8").splitlines())
        if salto < MAX_SALTOS:
            fila += [(i, salto + 1) for i in imports(arq)]
    return vistos, problemas


def caminhos_do_mapa(agents: Path) -> list[str]:
    """Caminhos entre crases na seção 'Onde está cada coisa' do AGENTS.md."""
    texto = agents.read_text(encoding="utf-8")
    m = re.search(r"^##+ .*Onde está cada coisa.*$", texto, re.MULTILINE)
    if not m:
        return []
    secao = texto[m.end():]
    fim = re.search(r"^##+ ", secao, re.MULTILINE)
    secao = secao[: fim.start()] if fim else secao
    return [c for c in _CAMINHO.findall(secao) if "*" not in c]


def conferir(raiz: Path | str = ".") -> list[str]:
    raiz = Path(raiz).resolve()
    problemas: list[str] = []
    claude, agents = raiz / "CLAUDE.md", raiz / "AGENTS.md"
    if not agents.exists():
        problemas.append("AGENTS.md não existe")
    if not claude.exists():
        return [*problemas, "CLAUDE.md não existe"]
    primeira = next((linha.strip() for linha in claude.read_text(encoding="utf-8").splitlines() if linha.strip()), "")
    if primeira != "@AGENTS.md":
        problemas.append("a primeira linha do CLAUDE.md não é @AGENTS.md")

    carga, quebrados = carga_sempre(raiz)
    problemas += quebrados
    total = sum(carga.values())
    if total > LIMITE_LINHAS:
        detalhe = ", ".join(f"{p.name} {n}" for p, n in carga.items())
        problemas.append(f"o que carrega sempre soma {total} linhas (limite {LIMITE_LINHAS}): {detalhe}")

    for regra in sorted((raiz / ".claude" / "rules").glob("**/*.md")):
        if not tem_paths(regra):
            problemas.append(f"{regra.relative_to(raiz)} sem paths: no cabeçalho (carregaria sempre)")

    if agents.exists():
        for caminho in caminhos_do_mapa(agents):
            if not (raiz / caminho).exists():
                problemas.append(f"o mapa do AGENTS.md cita {caminho}, que não existe")

    plano_ativo = raiz / "docs" / "plano-ativo.json"
    if plano_ativo.exists():
        plano = json.loads(plano_ativo.read_text(encoding="utf-8")).get("plano")
        if plano and not (raiz / plano).exists():
            problemas.append(f"o plano-ativo.json cita {plano}, que não existe")
    return problemas


def main(argv: list[str]) -> int:
    problemas = conferir(argv[0] if argv else ".")
    for p in problemas:
        print(f"T4: {p}", file=sys.stderr)
    if not problemas:
        print("instruções em três camadas: ok")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
