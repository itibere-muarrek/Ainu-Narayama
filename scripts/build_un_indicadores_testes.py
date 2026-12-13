"""
Extrai do cache da ONU (WPP 2024, variante média; data/raw/_cache, não versionado) o que os testes F2, F7 e F10 do PQDF-N* usam, para 30 países:
  data/raw/un_indicadores_testes.csv  — pais_codigo, ano, tfr, nrr (2000 a 2024)
  data/raw/un_projecao_testes.csv     — pais_codigo, pop_2024, pop_2049, pop_65mais_2024, pop_20_64_2024 (milhares)
Uso: python scripts/build_un_indicadores_testes.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from src.config import PAISES  # noqa: E402

CACHE = RAIZ / "data" / "raw" / "_cache"
cods = list(PAISES.keys())

di = pd.read_csv(CACHE / "demographic_indicators.csv.gz", usecols=["ISO3_code", "Time", "TFR", "NRR"], low_memory=False).dropna(subset=["ISO3_code"])
for c in ("Time", "TFR", "NRR"):
    di[c] = pd.to_numeric(di[c], errors="coerce")
di = di[di.ISO3_code.isin(cods) & di.Time.between(2000, 2024)].rename(columns={"ISO3_code": "pais_codigo", "Time": "ano", "TFR": "tfr", "NRR": "nrr"})
di["ano"] = di.ano.astype(int)
di.sort_values(["pais_codigo", "ano"]).to_csv(RAIZ / "data" / "raw" / "un_indicadores_testes.csv", index=False)

pr = pd.read_csv(CACHE / "proj.csv.gz", usecols=["ISO3_code", "Time", "AgeGrpStart", "PopTotal"], low_memory=False)
for c in ("Time", "AgeGrpStart", "PopTotal"):
    pr[c] = pd.to_numeric(pr[c], errors="coerce")
pr = pr[pr.ISO3_code.isin(cods)]


def soma(t, a0=0, a1=200):
    d = pr[(pr.Time == t) & (pr.AgeGrpStart >= a0) & (pr.AgeGrpStart < a1)]
    return d.groupby("ISO3_code").PopTotal.sum()


out = pd.DataFrame({"pop_2024": soma(2024), "pop_2049": soma(2049), "pop_65mais_2024": soma(2024, 65), "pop_20_64_2024": soma(2024, 20, 65)})
out.index.name = "pais_codigo"
out.round(3).to_csv(RAIZ / "data" / "raw" / "un_projecao_testes.csv")
print(len(di), "linhas de indicadores;", len(out), "países na projeção")
