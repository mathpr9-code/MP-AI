"""Replay: conversas já registradas passam de novo pelo núcleo, fora do ar.

Uso:
  python scripts/replay.py registros.jsonl --pacote meu_agente.pacote:PACOTE --fonte meu_agente.pacote:fonte

Sai a lista de turnos em que o movimento do núcleo novo difere do registrado. Cada divergência vira
caso na suíte de erros antes de qualquer mudança em produção (regra 8). Nenhum modelo é chamado: a
tradução e os apontamentos vêm do registro.

Toda rodada grava o seu registro em docs/evals/rodadas/: commit, base, linhas lidas, turnos rodados,
pulados e divergências. Turno pulado ou divergência reprova a rodada (código de saída 1).
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mp_agent import Apontamento, Trecho
from mp_agent.medicao import TurnoRegistrado, divergencias_como_dados, registro_da_rodada, rodar_replay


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
    ap.add_argument("--saida", type=Path, default=Path("docs/evals/rodadas"), help="onde gravar o registro da rodada")
    ap.add_argument("--nome", help="nome da rodada no arquivo (padrão: o nome do arquivo de registros)")
    args = ap.parse_args(argv)

    rodada = rodar_replay(carregar_registros(args.registros), importar(args.pacote), importar(args.fonte))
    print(f"{rodada.lidos} linhas lidas; {rodada.rodados} turnos de cliente rodados; {len(rodada.pulados)} pulados; {len(rodada.divergencias)} divergências")
    for d in rodada.divergencias:
        print(f"  {d.conversa} t{d.turno} {d.mensagem!r}: era {d.antes}, agora {d.agora} ({d.regra})")
    for p in rodada.pulados:
        print(f"  pulado: {p['conversa']} t{p['turno']} ({p['motivo']})")
    registro = registro_da_rodada("replay", args.registros, rodada.lidos, rodada.rodados, rodada.pulados, rodada.aprovada,
                                  {"divergencias": divergencias_como_dados(rodada)})
    args.saida.mkdir(parents=True, exist_ok=True)
    destino = args.saida / f"{datetime.now(tz=UTC).date().isoformat()}-replay-{args.nome or args.registros.stem}.json"
    destino.write_text(json.dumps(registro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"rodada {'aprovada' if rodada.aprovada else 'REPROVADA'}; registro em {destino}")
    return 0 if rodada.aprovada else 1


if __name__ == "__main__":
    raise SystemExit(main())
