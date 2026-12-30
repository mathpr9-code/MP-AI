"""T3 — conferência do passo antes do commit (regra 18: perguntar com contexto, corrigir na causa, sem remendo).

Quatro verificações, todas em código:

1. Proposta com contexto e o autorizo. O passo ativo de docs/plano-ativo.json traz `proposta` com as
   cinco chaves preenchidas (o_que, por_que, verificado, testado, impacto) e `autorizacao.texto` igual
   a "autorizo", escrito pelo Matheus. É o registro do "pedi permissão com contexto e recebi o sim"
   antes de agir; sem os dois, o commit é recusado (e a T1 já bloqueia a edição).
2. Nada fora do passo. Todo arquivo do commit está nos arquivos do passo ativo ou nos sempre_editaveis,
   venha de onde vier (edição, terminal, script, gerador). É a rede para o que o hook não consegue ver.
   O plano ativo e o plano citado passam com aviso: só o Matheus os muda, confira o diff. Os registros que as
   ferramentas gravam (auditoria e rodadas de teste) entram em qualquer commit.
3. Causa, não sintoma. Passo com `tipo: correcao` traz `causa` (etapa de origem, fronteira e rastro:
   id do trace no Langfuse ou do registro do turno) e o commit inclui um caso novo ou alterado em
   tests/error_suite/cases/ (ou na prova de bloqueio, .claude/hooks/prova.py, quando o erro é da trava;
   ou em tests/test_arquitetura.py, quando o erro é da arquitetura do projeto: árvore, alcance, instruções).
   Erro vira caso na etapa onde nasceu, antes da correção.
4. Sem remendo. Nenhum arquivo das pastas_de_codigo do plano (padrão: src/), em Python ou JS/TS, com marcador de remendo (TODO, FIXME, HACK, XXX, workaround,
   gambiarra) nem erro engolido (`except ...: pass`, `catch {}`). O que a máquina não pega (um `if` para um caso, um valor fixo para
   passar teste) é revisão do Matheus, mas o que dá para pegar é bloqueado aqui.

Uso: python scripts/conferir_passo.py [--commit]   (o pre-commit usa --commit, que lê os arquivos em stage)
Sai com 1 e a lista de problemas; 0 e "passo conferido: ok" quando não há nada.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

CHAVES_PROPOSTA = ("o_que", "por_que", "verificado", "testado", "impacto")
CHAVES_CAUSA = ("etapa", "fronteira", "rastro")
CASOS_FORA_DA_SUITE = (".claude/hooks/prova.py", "tests/test_arquitetura.py")   # erro da trava e erro de arquitetura
REGISTROS_DE_FERRAMENTA = ("docs/auditorias/", "docs/evals/rodadas/")            # gravados por auditar.py, replay.py e medir_traducao.py
MARCADORES = re.compile(r"\b(TODO|FIXME|HACK|XXX|[Ww]orkaround|[Gg]ambiarra)\b")  # TODO em maiúsculas: "todo assunto" não é marcador
EXTENSOES = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
EXCEPT_PASS = re.compile(r"except[^\n:]*:\s*(#[^\n]*)?\n?\s*pass\b")
CATCH_VAZIO = re.compile(r"catch\s*(\([^)]*\))?\s*\{(\s|//[^\n]*|/\*.*?\*/)*\}|\.catch\(\s*(\([^)]*\)|\w+)\s*=>\s*(\{\s*\}|null|undefined)\s*\)", re.S)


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


def _dentro(arquivo: str, entrada: str) -> bool:
    return arquivo == entrada.rstrip("/") or arquivo.startswith(entrada.rstrip("/") + "/")


def conferir_escopo(plano: dict, staged: list[str]) -> list[str]:
    ativo = next((p for p in plano["passos"] if p["id"] == plano["passo_ativo"]), None)
    if ativo is None:
        return []
    do_matheus = ["docs/plano-ativo.json", *([plano["plano"]] if plano.get("plano") else [])]
    permitidos = [*ativo.get("arquivos_permitidos", []), *plano.get("sempre_editaveis", []), *do_matheus, *REGISTROS_DE_FERRAMENTA]
    for a in staged:
        if a in do_matheus:
            print(f"aviso: {a} está no commit; só o Matheus muda este arquivo, confira o diff", file=sys.stderr)
    return [f"{a} fora dos arquivos permitidos do passo {ativo['id']}" for a in staged if not any(_dentro(a, p) for p in permitidos)]


def conferir_causa(plano: dict, staged: list[str] | None) -> list[str]:
    ativo = next((p for p in plano["passos"] if p["id"] == plano["passo_ativo"]), None)
    if ativo is None or ativo.get("tipo") != "correcao":
        return []
    problemas = []
    causa = ativo.get("causa") or {}
    vazias = [c for c in CHAVES_CAUSA if not str(causa.get(c, "")).strip()]
    if vazias:
        problemas.append(f"passo {ativo['id']}: correção sem causa ({', '.join(vazias)}); siga o rastro até a etapa onde o erro nasceu")
    if staged is not None and not any(a.startswith("tests/error_suite/cases/") or a in CASOS_FORA_DA_SUITE for a in staged):
        problemas.append(f"passo {ativo['id']}: correção sem caso novo ou alterado em tests/error_suite/cases/ (erro vira caso antes da correção)")
    return problemas


def conferir_remendo(raiz: Path, pastas: list[str]) -> list[str]:
    problemas = []
    arquivos = [a for p in pastas for a in sorted((raiz / p).rglob("*")) if a.suffix in EXTENSOES and "node_modules" not in a.parts]
    if not arquivos:
        print(f"aviso: nenhum código em {', '.join(pastas)}; confira pastas_de_codigo no plano", file=sys.stderr)
    for arq in arquivos:
        texto, nome = arq.read_text(encoding="utf-8"), arq.relative_to(raiz).as_posix()
        for n, linha in enumerate(texto.splitlines(), 1):
            if achado := MARCADORES.search(linha):
                problemas.append(f"{nome}:{n}: marcador de remendo ({achado.group(1)})")
        if (EXCEPT_PASS if arq.suffix == ".py" else CATCH_VAZIO).search(texto):
            problemas.append(f"{nome}: erro engolido (except ...: pass ou catch vazio)")
    return problemas


def em_stage(raiz: Path) -> list[str]:
    saida = subprocess.run(["git", "diff", "--cached", "--name-only", "--no-renames", "--relative", "-z"], cwd=raiz, capture_output=True, check=True).stdout
    return [a for a in saida.decode("utf-8").split("\0") if a]


def conferir(raiz: Path, staged: list[str] | None) -> list[str]:
    """staged=None confere só o passo e o código; com a lista do commit, confere também o escopo e o caso da correção."""
    plano = json.loads((raiz / "docs" / "plano-ativo.json").read_text(encoding="utf-8"))
    return [*conferir_proposta(plano), *conferir_escopo(plano, staged or []), *conferir_causa(plano, staged),
            *conferir_remendo(raiz, plano.get("pastas_de_codigo", ["src/"]))]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--commit", action="store_true", help="confere também os arquivos em stage")
    args = ap.parse_args(argv)
    problemas = conferir(args.raiz, em_stage(args.raiz) if args.commit else None)
    for p in problemas:
        print(f"T3: {p}", file=sys.stderr)
    if problemas:
        return 1
    print("passo conferido: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
