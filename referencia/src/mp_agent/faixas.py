"""Decisão por sinais: três faixas calibradas por campo.

A mesma leitura e os mesmos sinais produzem sempre a mesma decisão. Os limiares vêm de
``config/faixas.yaml`` (calibrados no passo 0.9), nunca do prompt nem do código.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml

Faixa = Literal["a_favor", "contra", "ambigua"]


@dataclass(frozen=True)
class Limiares:
    campo: str
    sinal: str
    a_favor: float
    contra: float
    ambigua: str  # caminho seguro, por nome

    def classificar(self, nota: float) -> Faixa:
        """Função pura: nota -> faixa. Sem modelo, sem estado."""
        alto, baixo = max(self.a_favor, self.contra), min(self.a_favor, self.contra)
        invertido = self.a_favor < self.contra  # ex.: fora_do_negocio, nota baixa confirma
        if invertido:
            if nota <= self.a_favor:
                return "a_favor"
            if nota >= self.contra:
                return "contra"
            return "ambigua"
        if nota >= alto:
            return "a_favor"
        if nota <= baixo:
            return "contra"
        return "ambigua"


def carregar_faixas(caminho: str | Path) -> dict[str, Limiares]:
    dados = yaml.safe_load(Path(caminho).read_text(encoding="utf-8")) or {}
    out: dict[str, Limiares] = {}
    for campo, cfg in dados.items():
        out[campo] = Limiares(
            campo=campo,
            sinal=str(cfg["sinal"]),
            a_favor=float(cfg["a_favor"]),
            contra=float(cfg["contra"]),
            ambigua=str(cfg["ambigua"]),
        )
    return out


@dataclass(frozen=True)
class DecisaoCampo:
    campo: str
    faixa: Faixa
    valor: str | None      # o valor lido pelo extrator, só quando a faixa é a_favor
    caminho_seguro: str | None  # só quando ambigua


def decidir_campo(limiares: Limiares, nota: float, valor_lido: str | None) -> DecisaoCampo:
    """Decide um campo de julgamento pelo sinal, nunca pela leitura do modelo sozinha."""
    faixa = limiares.classificar(nota)
    if faixa == "a_favor":
        return DecisaoCampo(limiares.campo, faixa, valor_lido, None)
    if faixa == "contra":
        return DecisaoCampo(limiares.campo, faixa, None, None)
    return DecisaoCampo(limiares.campo, faixa, None, limiares.ambigua)
