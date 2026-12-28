"""T3 — conferência do passo antes do commit (regra 18: perguntar com contexto, corrigir na causa, sem remendo).

Três verificações, todas em código:

1. Proposta com contexto e o autorizo. O passo ativo de docs/plano-ativo.json traz `proposta` com as
   cinco chaves preenchidas (o_que, por_que, verificado, testado, impacto) e `autorizacao.texto` igual
   a "autorizo", escrito pelo Matheus. É o registro do "pedi permissão com contexto e recebi o sim"
   antes de agir; sem os dois, o commit é recusado (e a T1 já bloqueia a edição).
2. Causa, não sintoma. Passo com `tipo: correcao` traz `causa` (etapa de origem, fronteira e rastro:
   id do trace no Langfuse ou do registro do turno) e o commit inclui um caso novo ou alterado em
   tests/error_suite/cases/. Erro vira caso na etapa onde nasceu, antes da correção.
3. Sem remendo. Nenhum arquivo de src/ com marcador de remendo (TODO, FIXME, HACK, XXX, workaround,
   gambiarra) nem `except ...: pass`. O que a máquina não pega (um `if` para um caso, um valor fixo para
   passar teste) é revisão do Matheus, mas o que dá para pegar é bloqueado aqui.

Uso: python scripts/conferir_passo.py [--staged "a.py b.py"]   (o pre-commit passa os arquivos em stage)
Sai com 1 e a lista de problemas; 0 e "passo conferido: ok" quando não há nada.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CHAVES_PROPOSTA = ("o_que", "por_que", "verificado", "testado", "impacto")
CHAVES_CAUSA = ("etapa", "fronteira", "rastro")
MARCADORES = re.compile(r"\b(TODO|FIXME|HACK|XXX|[Ww]orkaround|[Gg]ambiarra)\b")  # TODO em maiúsculas: "todo assunto" não é marcador
EXCEPT_PASS = re.compile(r"except[^\n:]*:\s*(#[^\n]*)?\n\s*pass\b")


def conferir_proposta(plano: dict) -> list[str]:
    ativo = next((p for p in plano["passos"] if p["id"] == plano["passo_ativo"]), None)
    if ativo is None:
        return [f"passo ativo {plano['passo_ativo']!r} não existe no plano"]
    problemas = []
    proposta = ativo.get("proposta") or {}
    vazias = [c for c in CHAVES_PROPOSTA if not str(proposta.get(c, "")).strip()]
    if vazias:
        problemas.append(f"passo {ativo['id']}: proposta sem {', '.join(vazias)} (o agente propõe com contexto antes de agir)")
    if str((ativo.get("autorizacao") or {}).get("texto", "")).strip().lower() != "autorizo":
        problemas.append(f"passo {ativo['id']}: sem o 'autorizo' do Matheus no campo autorizacao")
    return problemas


def conferir_causa(plano: dict, staged: list[str]) -> list[str]:
    ativo = next((p for p in plano["passos"] if p["id"] == plano["passo_ativo"]), None)
    if ativo is None or ativo.get("tipo") != "correcao":
        return []
    problemas = []
    causa = ativo.get("causa") or {}
    vazias = [c for c in CHAVES_CAUSA if not str(causa.get(c, "")).strip()]
    if vazias:
        problemas.append(f"passo {ativo['id']}: correção sem causa ({', '.join(vazias)}); siga o rastro até a etapa onde o erro nasceu")
    if not any(a.replace("\\", "/").startswith("tests/error_suite/cases/") for a in staged):
        problemas.append(f"passo {ativo['id']}: correção sem caso novo ou alterado em tests/error_suite/cases/ (erro vira caso antes da correção)")
    return problemas


def conferir_remendo(raiz: Path) -> list[str]:
    problemas = []
    for arq in sorted((raiz / "src").rglob("*.py")):
        texto = arq.read_text(encoding="utf-8")
        for n, linha in enumerate(texto.splitlines(), 1):
            if MARCADORES.search(linha):
                problemas.append(f"{arq.relative_to(raiz)}:{n}: marcador de remendo ({MARCADORES.search(linha).group(1)})")
        if EXCEPT_PASS.search(texto):
            problemas.append(f"{arq.relative_to(raiz)}: except que engole erro (except ...: pass)")
    return problemas


def conferir(raiz: Path, staged: list[str]) -> list[str]:
    plano = json.loads((raiz / "docs" / "plano-ativo.json").read_text(encoding="utf-8"))
    return conferir_proposta(plano) + conferir_causa(plano, staged) + conferir_remendo(raiz)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--staged", default="", help="arquivos em stage, separados por espaço ou quebra de linha")
    args = ap.parse_args(argv)
    problemas = conferir(args.raiz, args.staged.split())
    for p in problemas:
        print(f"T3: {p}", file=sys.stderr)
    if problemas:
        return 1
    print("passo conferido: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
