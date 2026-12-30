"""Mede a tradução de um extrator contra o gold set, em N passagens.

Uso:
  python scripts/medir_traducao.py docs/evals/gold/dev --tradutor meu_agente.extrator:traduzir --passagens 5 --modelo haiku-5.5

`--tradutor` é `modulo:funcao`, uma função (mensagem, ultima_fala, expectativa) -> list[Trecho]: é ela que
chama o modelo. Sem `--tradutor`, roda em modo de prova: devolve a própria tradução esperada (serve para
testar o gold set e o script). O resultado vai para docs/evals/rodadas/<data>-<modelo>.json.
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mp_agent import Trecho
from mp_agent.medicao import ItemGold, medir, registro_da_rodada


def carregar_gold(pasta: Path) -> list[ItemGold]:
    itens: list[ItemGold] = []
    for arq in sorted(pasta.glob("*.yaml")):
        for d in yaml.safe_load(arq.read_text(encoding="utf-8")) or []:
            itens.append(ItemGold(d["id"], d["mensagem"], [Trecho(**t) for t in d["traducao_esperada"]],
                                  d.get("ultima_fala"), d.get("expectativa"), dict(d.get("ligacao_esperada", {}))))
    return itens


def importar(caminho: str):
    modulo, nome = caminho.split(":")
    return getattr(importlib.import_module(modulo), nome)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gold", type=Path)
    ap.add_argument("--tradutor", help="modulo:funcao que chama o modelo")
    ap.add_argument("--passagens", type=int, default=5)
    ap.add_argument("--modelo", default="prova")
    ap.add_argument("--saida", type=Path, default=Path("docs/evals/rodadas"))
    args = ap.parse_args(argv)

    itens = carregar_gold(args.gold)
    if not itens:
        print(f"nenhum item em {args.gold}")
        return 1
    if args.tradutor:
        tradutor = importar(args.tradutor)
    else:
        esperado = {i.mensagem: i.traducao_esperada for i in itens}

        def tradutor(m, u, e):  # modo de prova: devolve o esperado
            return esperado[m]
    rodada = medir(itens, tradutor, args.passagens, args.modelo)
    print(rodada.resumo())
    for linha in rodada.por_item:
        if not linha["exato"] or not linha["estavel"]:
            print(f"  {linha['item']}: certos {linha['trechos_certos']} a_mais {linha['a_mais']}")
    args.saida.mkdir(parents=True, exist_ok=True)
    destino = args.saida / f"{datetime.now(tz=UTC).date().isoformat()}-{args.modelo}.json"
    registro = registro_da_rodada("traducao", args.gold, len(itens), len(rodada.por_item), [], True, rodada.__dict__)
    destino.write_text(json.dumps(registro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"rodada gravada em {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
