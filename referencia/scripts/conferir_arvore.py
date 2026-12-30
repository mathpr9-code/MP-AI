"""T4 — a árvore do projeto: cada coisa no seu lugar, e nada fora dele (decisão de 29/12/2026).

Cinco verificações, sobre o que o Git versiona ou vai versionar:

1. Raiz e docs/ só com o que a árvore do framework prevê. Arquivo solto, pasta de rascunho, cópia
   de segurança: recusados. O que é só deste projeto entra em `arvore_do_projeto`, no plano ativo,
   que só o Matheus muda.
2. Pastas e arquivos obrigatórios existem.
3. Pasta obrigatória tem ao menos um arquivo versionado: o Git não leva pasta vazia, e num clone novo
   ela some. Sem conteúdo ainda, leva um `.gitkeep`.
4. O ambiente virtual fica na máquina: o `.gitignore` lista `.venv`.
5. Uma configuração só para o pytest: no `pyproject.toml`. Um `pytest.ini` ao lado dele vence, mesmo vazio,
   e a configuração do `pyproject.toml` deixa de valer sem aviso.

Uso: python scripts/conferir_arvore.py
Sai com 1 e a lista de problemas; 0 e "árvore conferida: ok" quando não há nada.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

RAIZ_PERMITIDA = {
    "AGENTS.md", "CLAUDE.md", "README.md", "PRODUCT.md", "CONTEXT.md", "LICENSE",
    ".env", ".env.production", ".env.example", ".gitignore", ".gitattributes",
    "requirements.txt", "pyproject.toml",
    ".claude", ".vscode", "config", "db", "docs", "prompts", "scripts", "src", "tests",
}
DOCS_PERMITIDO = {
    "FRAMEWORK.md", "plano-ativo.json", "historico.md", "pendencias.md",
    "plans", "decisoes", "agents", "architecture", "blocks", "stages", "conversation", "policies", "sources",
    "data", "evals", "auditorias", "framework",
}
PASTAS_OBRIGATORIAS = (
    ".claude/hooks", "db/migrations", "docs/data", "docs/decisoes", "docs/plans",
    "docs/evals/rodadas", "docs/auditorias", "scripts", "src", "tests/error_suite/cases",
)
ARQUIVOS_OBRIGATORIOS = ("AGENTS.md", "CLAUDE.md", "README.md", ".gitignore", "requirements.txt", "docs/plano-ativo.json", "docs/historico.md", "docs/pendencias.md")
LOCAIS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".ruff_cache", "node_modules", ".idea", ".DS_Store"}   # da máquina, nunca do projeto


def versionados(raiz: Path) -> list[str]:
    """O que o Git versiona ou vai versionar. Fora de um repositório, o que está na pasta."""
    git = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=raiz, capture_output=True, check=False)
    if git.returncode == 0:
        arquivos = [a for a in git.stdout.decode("utf-8").split("\0") if a and (raiz / a).exists()]
    else:
        arquivos = [a.relative_to(raiz).as_posix() for a in raiz.rglob("*") if a.is_file()]
    return [a for a in arquivos if not (set(Path(a).parts) & LOCAIS)]


def _dentro(arquivo: str, entrada: str) -> bool:
    return arquivo == entrada.rstrip("/") or arquivo.startswith(entrada.rstrip("/") + "/")


def conferir(raiz: Path) -> list[str]:
    plano = raiz / "docs" / "plano-ativo.json"
    do_projeto = json.loads(plano.read_text(encoding="utf-8")).get("arvore_do_projeto", []) if plano.exists() else []
    arquivos = versionados(raiz)
    problemas: set[str] = set()
    for a in arquivos:
        if any(_dentro(a, extra) for extra in do_projeto):
            continue
        partes = Path(a).parts
        if a == "pytest.ini":
            continue                                   # tratado abaixo, com a mensagem própria
        if partes[0] not in RAIZ_PERMITIDA:
            problemas.add(f"{partes[0]}: fora da árvore do projeto")
        elif partes[0] == "docs" and partes[1] not in DOCS_PERMITIDO:
            problemas.add(f"docs/{partes[1]}: fora da árvore do projeto")
    problemas |= {f"{a}: arquivo obrigatório ausente" for a in ARQUIVOS_OBRIGATORIOS if a not in arquivos}
    ignorar = raiz / ".gitignore"
    if ignorar.exists() and ".venv" not in ignorar.read_text(encoding="utf-8"):
        problemas.add(".gitignore: não lista .venv (o ambiente virtual não vai para o Git)")
    if "pytest.ini" in arquivos and "pyproject.toml" in arquivos and not any(_dentro("pytest.ini", extra) for extra in do_projeto):
        problemas.add("pytest.ini: a configuração do pytest fica no pyproject.toml; com os dois, o pytest.ini vence e a do pyproject deixa de valer")
    problemas |= {f"{p}: pasta obrigatória sem arquivo versionado (ponha um .gitkeep)" for p in PASTAS_OBRIGATORIAS if not any(_dentro(a, p) for a in arquivos)}
    return sorted(problemas)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    problemas = conferir(args.raiz)
    for p in problemas:
        print(f"T4: {p}", file=sys.stderr)
    if problemas:
        return 1
    print("árvore conferida: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
