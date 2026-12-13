"""
Fator L e λ (proxy) a partir do Banco Mundial (WDI), para os 30 países.

L (Fator de Glocalização, proxy principal da tese, Anexo 1, 2.5): L = 1 − importações / PIB, limitado a [0, 1].
λ (Fator de Compensação Tecnológica), "Proxy de Produtividade Industrial" (Y_ind / L_ind): a tese define λ = Y_ind / L_ind; em dólares isso
não é adimensional e não entra em 1 / (1 + λ). Forma adotada: produtividade da indústria relativa à da economia,
    λ = (Y_ind / L_ind) / (PIB / emprego total) = (valor adicionado da indústria, % do PIB) / (emprego na indústria, % do emprego),
adimensional e sem depender da amostra. λ > 1: a indústria é mais produtiva que a média da economia. Não é o índice composto de automação
(densidade robótica, tarefas automatizáveis, capital digital), que a tese prefere; o rótulo é Proxy de Produtividade Industrial.

Fonte: data/raw/wdi_glocalizacao.csv (scripts/build_wdi_raw.py). O último ano disponível de 2018 a 2024 fica na coluna `ano`.
Lacuna: a Nigéria não tem importações/PIB no WDI; L e λ ficam None quando falta uma das séries.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd

ARQUIVO = Path(__file__).resolve().parent.parent / "data" / "raw" / "wdi_glocalizacao.csv"
IMP, VA, EMP = "NE.IMP.GNFS.ZS", "NV.IND.TOTL.ZS", "SL.IND.EMPL.ZS"


@lru_cache(maxsize=1)
def _dados() -> pd.DataFrame:
    return pd.read_csv(ARQUIVO)


def _valor(iso: str, indicador: str):
    d = _dados()
    linha = d[(d.pais_codigo == iso) & (d.indicador == indicador)]
    return None if linha.empty else (int(linha.ano.iloc[0]), float(linha.valor.iloc[0]))


def fator_l(iso: str) -> float | None:
    """L = 1 − importações/PIB, em [0, 1]; None sem a série."""
    v = _valor(iso, IMP)
    return None if v is None else min(1.0, max(0.0, 1.0 - v[1] / 100.0))


def lambda_proxy(iso: str) -> float | None:
    """λ (proxy de produtividade industrial relativa): VA da indústria (% PIB) / emprego na indústria (% emprego)."""
    va, emp = _valor(iso, VA), _valor(iso, EMP)
    if va is None or emp is None or emp[1] <= 0:
        return None
    return va[1] / emp[1]


def tabela(paises: list[str]) -> pd.DataFrame:
    linhas = []
    for iso in paises:
        v = {i: _valor(iso, i) for i in (IMP, VA, EMP)}
        linhas.append({"codigo": iso, "L": fator_l(iso), "lambda": lambda_proxy(iso),
                       "ano_imp": v[IMP][0] if v[IMP] else None, "ano_va": v[VA][0] if v[VA] else None,
                       "ano_emp": v[EMP][0] if v[EMP] else None})
    return pd.DataFrame(linhas).set_index("codigo")
