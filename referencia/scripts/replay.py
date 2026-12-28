"""Replay: conversas já registradas passam de novo pelo núcleo, fora do ar.

Uso:
  python scripts/replay.py registros.jsonl --pacote meu_agente.pacote:PACOTE --fonte meu_agente.pacote:fonte

Sai a lista de turnos em que o movimento do núcleo novo difere do registrado. Cada divergência vira
caso na suíte de erros antes de qualquer mudança em produção (regra 8). Nenhum modelo é chamado: a
tradução e os apontamentos vêm do registro.
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mp_agent import Apontamento, Trecho  # noqa: E402
from mp_agent.medicao import TurnoRegistrado, replay  # noqa: E402


def carregar_registros(arq: Path) -> list[TurnoRegistrado]:
    regs = []
    for linha in arq.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        d = json.loads(linha)
        regs.append(TurnoRegistrado(
            d["conversa"], d["mensagem"], d.get("autor", "cliente"),
            [Trecho(**t) for t in d.get("traducao", [])],
            [Apontamento(a["trecho"], a.get("alvo"), a.get("resposta")) for a in d.get("apontamentos", [])],
            d.get("movimento"), d.get("assunto"), d.get("pergunta"),
        ))
    return regs


def importar(caminho: str):
    modulo, nome = caminho.split(":")
    return getattr(importlib.import_module(modulo), nome)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("registros", type=Path)
    ap.add_argument("--pacote", required=True, help="modulo:objeto Pacote do agente")
    ap.add_argument("--fonte", required=True, help="modulo:funcao (tipo, chaves) -> fatos")
    args = ap.parse_args(argv)

    divergencias, turnos = replay(carregar_registros(args.registros), importar(args.pacote), importar(args.fonte))
    print(f"{turnos} turnos de cliente; {len(divergencias)} divergências")
    for d in divergencias:
        print(f"  {d.conversa} t{d.turno} {d.mensagem!r}: era {d.antes}, agora {d.agora} ({d.regra})")
    return 1 if divergencias else 0


if __name__ == "__main__":
    raise SystemExit(main())
