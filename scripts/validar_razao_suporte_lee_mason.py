"""
Validação da razão de suporte econômica (H5 do Paper 3) contra Lee e Mason (2010, Demography 47-S, S151–S172, Figura 5 e texto).

Definição (Lee e Mason 2010): razão de suporte = renda do trabalho agregada / consumo agregado = Σ YL(a)·P(a) / Σ C(a)·P(a), com os perfis por idade da NTA
divididos pela média da renda do trabalho de 30 a 49 anos (padrão NTA). Mudança 2010–2050 em % ao ano = (SR2050/SR2010)^(1/40) − 1.

Benchmarks do paper (ONU rev. 2008, perfis de 1998–2004): Japão −0,7%, Espanha −0,8%, EUA −0,3%, China −0,4%, Índia +0,2%, Quênia +0,6%.
Aqui: ONU WPP 2024 (hist.csv.gz de data/raw/_cache para 2010; motor src/projecao.py para 2050) e os perfis NTA do repositório. Duas variantes:
  A) perfil próprio constante;
  B) como no paper para os países ricos: perfil médio de JPN, USA, DEU e SWE (normalizados) constante; para CHN e IND o perfil próprio converge
     linearmente ao perfil médio dos ricos até 2050 (o paper usa datas de chegada não informadas; 2050 é o limite superior da convergência).

Também calcula H5: razão de suporte Meta (TFR 2,1 em 25 anos) menos Tendência (ONU), em 2050 e 2099, para ITA, KOR e CRI, com o perfil próprio constante.
Estudo exploratório. Rodar da raiz:  python scripts/validar_razao_suporte_lee_mason.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.nta_derivados import perfil
from src.projecao import ANO_BASE, projetar, trajetoria_tfr

HIST = RAIZ / "data" / "raw" / "_cache" / "hist.csv.gz"
BENCH = {"JPN": -0.7, "USA": -0.3, "CHN": -0.4, "IND": +0.2}
RICOS = ("JPN", "USA", "DEU", "SWE")


def pop_2010(isos) -> dict:
    h = pd.read_csv(HIST, usecols=["ISO3_code", "Time", "AgeGrpStart", "PopTotal", "Variant"], low_memory=False)
    h = h[(h.Time == 2010) & (h.ISO3_code.isin(isos))]
    h = h.assign(PopTotal=pd.to_numeric(h.PopTotal, errors="coerce"))
    return {iso: g.sort_values("AgeGrpStart").PopTotal.values for iso, g in h.groupby("ISO3_code")}


def norm(iso: str):
    _, c = perfil(iso, "C")
    _, y = perfil(iso, "YL")
    m = y[30:50].mean()
    return c / m, y / m


def sr(c, y, pop) -> float:
    return float((y * pop).sum() / (c * pop).sum())


def pop_ano(iso: str, ano: int, res=None) -> np.ndarray:
    res = res or projetar(iso)
    return res.pop.sum(axis=0)[:, ano - ANO_BASE]


def variacao_anual(a: float, b: float, anos: int = 40) -> float:
    return 100 * ((b / a) ** (1 / anos) - 1)


def main() -> list[str]:
    p10 = pop_2010(list(BENCH) + ["ITA", "KOR", "CRI"])
    cy_rico = [norm(i) for i in RICOS]
    c_rico = np.mean([x[0] for x in cy_rico], axis=0)
    y_rico = np.mean([x[1] for x in cy_rico], axis=0)
    linhas = ["| País | Perfil próprio (ano) | A) perfil próprio, %/ano | B) como Lee e Mason, %/ano | Lee e Mason, %/ano |", "|---|---|---|---|---|"]
    out = {}
    for iso, b in BENCH.items():
        ano_p = perfil(iso, "C")[0]
        c, y = norm(iso)
        P10, P50 = p10[iso], pop_ano(iso, 2050)
        a_ = variacao_anual(sr(c, y, P10), sr(c, y, P50))
        if iso in ("JPN", "USA"):
            b_ = variacao_anual(sr(c_rico, y_rico, P10), sr(c_rico, y_rico, P50))
        else:   # convergência linear do perfil próprio ao dos ricos até 2050: SR de 2050 com o perfil médio, SR de 2010 com o próprio
            b_ = variacao_anual(sr(c, y, P10), sr(c_rico, y_rico, P50))
        out[iso] = (a_, b_, b)
        linhas.append(f"| {iso} | {ano_p} | {a_:+.2f} | {b_:+.2f} | {b:+.1f} |")
    h5 = ["| País | SR 2024 | 2050 Tendência | 2050 Meta | Meta−Tend. 2050 | 2099 Tendência | 2099 Meta | Meta−Tend. 2099 |", "|---|---|---|---|---|---|---|---|"]
    h5v = {}
    for iso in ("ITA", "KOR", "CRI"):
        c, y = norm(iso)
        t = projetar(iso)
        m = projetar(iso, trajetoria_tfr(iso, 2.1, 25))
        v = {a: (sr(c, y, pop_ano(iso, a, t)), sr(c, y, pop_ano(iso, a, m))) for a in (2024, 2050, 2099)}
        h5v[iso] = v
        h5.append(f"| {iso} | {v[2024][0]:.3f} | {v[2050][0]:.3f} | {v[2050][1]:.3f} | {v[2050][1] - v[2050][0]:+.3f} | {v[2099][0]:.3f} | {v[2099][1]:.3f} | {v[2099][1] - v[2099][0]:+.3f} |")
    return linhas, h5, out, h5v


if __name__ == "__main__":
    a, b, _, _ = main()
    print("\n".join(a), "\n")
    print("\n".join(b))
