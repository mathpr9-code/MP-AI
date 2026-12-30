"""Auditoria antes do deploy — um comando só (decisão de 29/12/2026).

Roda, nesta ordem, e para de valer no primeiro item vermelho:

 1. árvore de trabalho limpa: audita-se um commit, não um rascunho
 2. bibliotecas instaladas iguais ao requirements.txt (versão fixa, ==)
 3. pip check: as instaladas são compatíveis entre si
 4. pytest inteiro: suíte de erros, casos da conversa, alcance do modelo de dados, arquitetura
 5. ruff: código limpo
 6. bandit em src e scripts, severidade média e alta (o commit barra só a alta)
 7. pip-audit: nenhuma dependência com vulnerabilidade conhecida
 8. instruções em três camadas, passo ativo e árvore do projeto
 9. prova de bloqueio das travas
10. replay das conversas reais, quando o plano ativo as declara no campo `replay`

Tudo verde: grava docs/auditorias/AAAA-MM-DD-<commit>.json. Um item vermelho: não grava nada.
O go-live (T5) chama `python scripts/auditar.py --conferir`, que só passa se existe auditoria aprovada
do commit que vai subir; depois dela só podem ter mudado os registros.

Uso: python scripts/auditar.py            roda a auditoria e grava o registro
     python scripts/auditar.py --conferir confere o registro, sem rodar nada
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

REGISTROS = ("docs/auditorias/", "docs/evals/rodadas/")       # o que a própria auditoria e as rodadas gravam
FIXA = re.compile(r"^([A-Za-z0-9_.\-]+)==([^\s;#]+)")
SEM_AUDITORIA = "nenhuma auditoria aprovada para o commit que vai subir; rode python scripts/auditar.py"


@dataclass
class Item:
    nome: str
    ok: bool
    detalhe: str


def versao_instalada(nome: str) -> str | None:
    try:
        return metadata.version(nome)
    except metadata.PackageNotFoundError:
        return None


def conferir_instalado(requirements: str, versao_de: Callable[[str], str | None]) -> list[str]:
    """Cada linha do requirements.txt tem versão fixa e é a que está instalada."""
    problemas = []
    for linha in (bruta.strip() for bruta in requirements.splitlines()):
        if not linha or linha.startswith("#"):
            continue
        fixa = FIXA.match(linha)
        if not fixa:
            problemas.append(f"{linha}: sem versão fixa (use ==)")
            continue
        nome, pedida = fixa.groups()
        instalada = versao_de(nome)
        if instalada is None:
            problemas.append(f"{nome}: não instalada (requirements.txt pede {pedida})")
        elif instalada != pedida:
            problemas.append(f"{nome}: instalada {instalada}, requirements.txt pede {pedida}")
    return problemas


def _git(raiz: Path, *args: str) -> list[str]:
    saida = subprocess.run(["git", *args], cwd=raiz, capture_output=True, check=False)
    return [a for a in saida.stdout.decode("utf-8").split("\0") if a.strip()] if saida.returncode == 0 else []


def _registros(raiz: Path) -> list[str]:
    plano = raiz / "docs" / "plano-ativo.json"
    return [*REGISTROS, *(json.loads(plano.read_text(encoding="utf-8")).get("sempre_editaveis", []) if plano.exists() else [])]


def _fora_dos_registros(raiz: Path, arquivos: list[str]) -> list[str]:
    registros = _registros(raiz)
    return [a for a in arquivos if not any(a == r.rstrip("/") or a.startswith(r.rstrip("/") + "/") for r in registros)]


def _rodar(raiz: Path, nome: str, comando: list[str]) -> Item:
    r = subprocess.run(comando, cwd=raiz, capture_output=True, text=True, check=False)
    linhas = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]
    return Item(nome, r.returncode == 0, (linhas[-1] if linhas else "sem saída")[:200])


def _replay(raiz: Path) -> Item:
    plano = json.loads((raiz / "docs" / "plano-ativo.json").read_text(encoding="utf-8"))
    if "replay" not in plano:
        return Item("replay das conversas reais", False, "o plano ativo não diz se o cliente tem conversas: campo replay ausente (null se não tem)")
    if plano["replay"] is None:
        return Item("replay das conversas reais", True, "o plano ativo declara que o cliente não tem conversas")
    r = plano["replay"]
    return _rodar(raiz, "replay das conversas reais", [sys.executable, "scripts/replay.py", r["registros"], "--pacote", r["pacote"], "--fonte", r["fonte"],
                                                       "--nome", r.get("nome", "conversas")])


def itens(raiz: Path) -> list[Item]:
    py = sys.executable
    sujos = _fora_dos_registros(raiz, [*_git(raiz, "ls-files", "-z", "-m", "-d", "-o", "--exclude-standard"), *_git(raiz, "diff", "--cached", "--name-only", "--relative", "-z")])
    faltas = conferir_instalado((raiz / "requirements.txt").read_text(encoding="utf-8"), versao_instalada)
    return [
        Item("árvore de trabalho limpa", not sujos, "ok" if not sujos else "fora do commit: " + ", ".join(sorted(set(sujos))[:5])),
        Item("bibliotecas iguais ao requirements.txt", not faltas, "ok" if not faltas else "; ".join(faltas)),
        _rodar(raiz, "pip check", [py, "-m", "pip", "check"]),
        _rodar(raiz, "pytest", [py, "-m", "pytest", "-q"]),
        _rodar(raiz, "ruff", [py, "-m", "ruff", "check", "src", "tests", "scripts", ".claude/hooks"]),
        _rodar(raiz, "bandit (média e alta)", [py, "-m", "bandit", "-q", "-ll", "-r", "src", "scripts"]),
        _rodar(raiz, "pip-audit", [py, "-m", "pip_audit", "-r", "requirements.txt"]),
        _rodar(raiz, "instruções em três camadas", [py, "scripts/conferir_instrucoes.py"]),
        _rodar(raiz, "passo ativo", [py, "scripts/conferir_passo.py"]),
        _rodar(raiz, "árvore do projeto", [py, "scripts/conferir_arvore.py"]),
        _rodar(raiz, "prova de bloqueio", ["bash", ".claude/hooks/prova.sh"]),
        _replay(raiz),
    ]


def gravar(raiz: Path, resultado: list[Item]) -> Path:
    vermelhos = [i.nome for i in resultado if not i.ok]
    if vermelhos:
        raise ValueError(f"item vermelho: {', '.join(vermelhos)}; auditoria não é gravada")
    commit = (_git(raiz, "rev-parse", "HEAD") or ["sem-git"])[0].strip()
    agora = datetime.now(tz=UTC)
    destino = raiz / "docs" / "auditorias" / f"{agora.date().isoformat()}-{commit[:7]}.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    registro = {"commit": commit, "data": agora.isoformat(timespec="seconds"), "aprovado": True, "itens": [asdict(i) for i in resultado]}
    destino.write_text(json.dumps(registro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return destino


def conferir_registro(raiz: Path) -> list[str]:
    """T5: existe auditoria aprovada do commit que vai subir, e depois dela só mudaram registros."""
    atual = (_git(raiz, "rev-parse", "HEAD") or [""])[0].strip()
    for arq in sorted((raiz / "docs" / "auditorias").glob("*.json"), reverse=True):
        registro = json.loads(arq.read_text(encoding="utf-8"))
        commit = registro.get("commit", "")
        if not registro.get("aprovado") or not _git(raiz, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}"):
            continue
        if commit == atual or not _fora_dos_registros(raiz, _git(raiz, "diff", "--name-only", "--relative", "-z", commit, "HEAD")):
            return []
    return [SEM_AUDITORIA]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--conferir", action="store_true", help="só confere se o commit atual tem auditoria aprovada (T5)")
    args = ap.parse_args(argv)
    if args.conferir:
        problemas = conferir_registro(args.raiz)
        print(f"T5: {problemas[0]}" if problemas else "auditoria conferida: ok", file=sys.stderr if problemas else sys.stdout)
        return 1 if problemas else 0
    resultado = itens(args.raiz)
    for i in resultado:
        print(f"{'ok      ' if i.ok else 'VERMELHO'}  {i.nome}: {i.detalhe}")
    try:
        destino = gravar(args.raiz, resultado)
    except ValueError as erro:
        print(f"auditoria REPROVADA — {erro}", file=sys.stderr)
        return 1
    print(f"auditoria aprovada; registro em {destino.relative_to(args.raiz)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
