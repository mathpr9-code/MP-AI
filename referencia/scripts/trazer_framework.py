"""Traz o framework para dentro do projeto, em partes, para consulta.

Copia docs/partes/ do repositório MP-AI para docs/framework/ deste projeto e grava docs/framework/VERSAO
com o commit de origem. A cópia é inteira: parte que saiu do framework sai daqui também. O framework não
é carregado em toda sessão; o agente abre a parte do assunto, pelo mapa do AGENTS.md.

Quem roda é o Matheus: docs/framework/ é protegido pela trava.

Uso: python scripts/trazer_framework.py <pasta do clone do MP-AI>
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path


def trazer(origem: Path, projeto: Path) -> list[str]:
    partes = sorted((origem / "docs" / "partes").glob("*.md"))
    if not partes:
        raise FileNotFoundError(f"{origem}/docs/partes/ não tem as partes do framework")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=origem, capture_output=True, text=True, check=True).stdout.strip()
    destino = projeto / "docs" / "framework"
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    for parte in partes:
        shutil.copyfile(parte, destino / parte.name)
    (destino / "VERSAO").write_text(f"MP-AI {commit}\ntrazido em {datetime.now(tz=UTC).date().isoformat()}\n", encoding="utf-8")
    return [p.name for p in partes]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("origem", type=Path, help="pasta do clone do MP-AI")
    ap.add_argument("--projeto", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    partes = trazer(args.origem, args.projeto)
    print(f"{len(partes)} partes em docs/framework/; versão em docs/framework/VERSAO")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
