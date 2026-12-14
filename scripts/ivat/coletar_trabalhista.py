"""
IVAT · bloco trabalhista da taxa aplicada: coleta dos deveres trabalhistas por país (decisão 10 do autor, 14/12/2026).

Fontes (gratuitas):
  Banco Mundial, Employing Workers (EW20, coleta de maio de 2019; sucessor do "Labor Market Regulation" do Doing
  Business). Caso-padrão: trabalhador da indústria. Por cidade nos países grandes (ex.: São Paulo e Rio de Janeiro):
  o país é a média das cidades (princípio territorial). Variáveis usadas:
    jornada_dia            jornada diária padrão (h)
    dias_semana_max        máximo de dias de trabalho por semana
    adicional_extra_pct    adicional de hora extra (% da hora)
    ferias_dias            férias pagas, média de 1, 5 e 10 anos de casa (dias úteis)
    aviso_semanas          aviso prévio na dispensa, média de 1, 5 e 10 anos (semanas de salário)
    indenizacao_semanas    indenização na dispensa, média de 1, 5 e 10 anos (semanas de salário)
  OIT, ILOSTAT (HOW_TEMP_SEX_ECO_NB_A): horas semanais efetivamente trabalhadas, indústria (ECO_SECTOR_IND) e total.
O 13º salário (e equivalentes, como aguinaldo) não está em nenhuma das duas fontes: pendente.

Saída: data/ivat/raw/trabalhista.csv  (codigo, fonte, indicador, ano, valor, n_unidades)
Uso:   python scripts/ivat/coletar_trabalhista.py
"""

from __future__ import annotations

import io
import sys
import tempfile
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src.config import PAISES  # noqa: E402

SAIDA = RAIZ / "data" / "ivat" / "raw" / "trabalhista.csv"
UA = {"User-Agent": "AINU.Systems-research"}
EW = "https://www.worldbank.org/content/dam/employing-workers/Employing-Workers-data.xlsx"
ILO = ("https://rplumber.ilo.org/data/indicator/?id=HOW_TEMP_SEX_ECO_NB_A&ref_area={}&sex=SEX_T"
       "&timefrom=2015&format=.csv")
NOMES_EW = {"Argentina": "ARG", "Australia": "AUS", "Brazil": "BRA", "Chile": "CHL", "China": "CHN",
            "Congo, Dem. Rep.": "COD", "Costa Rica": "CRI", "Germany": "DEU", "Egypt, Arab Rep.": "EGY",
            "Ethiopia": "ETH", "France": "FRA", "United Kingdom": "GBR", "Indonesia": "IDN", "India": "IND",
            "Iran, Islamic Rep.": "IRN", "Italy": "ITA", "Japan": "JPN", "Korea, Rep.": "KOR", "Morocco": "MAR",
            "Mexico": "MEX", "Nigeria": "NGA", "Poland": "POL", "Paraguay": "PRY", "Russian Federation": "RUS",
            "Saudi Arabia": "SAU", "Sweden": "SWE", "Thailand": "THA", "United States": "USA", "Vietnam": "VNM",
            "South Africa": "ZAF"}
# posição das colunas no EW20 (a planilha tem cabeçalhos longos; ver docstring)
COLUNAS_EW = {7: "jornada_dia", 8: "dias_semana_max", 11: "adicional_extra_pct", 18: "ferias_dias",
              30: "aviso_semanas", 34: "indenizacao_semanas"}


def ler(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
        return r.read()


def employing_workers() -> pd.DataFrame:
    with tempfile.TemporaryDirectory() as tmp:
        arq = Path(tmp) / "ew20.xlsx"
        arq.write_bytes(ler(EW))
        d = pd.read_excel(arq, header=0)
    d = d.iloc[1:, 1:]
    d.columns = ["local"] + list(range(1, d.shape[1]))
    d["codigo"] = d["local"].astype(str).str.split(" - ").str[0].map(NOMES_EW)
    d = d.dropna(subset=["codigo"])
    x = d[["codigo", *COLUNAS_EW]].rename(columns=COLUNAS_EW)
    for c in COLUNAS_EW.values():
        x[c] = pd.to_numeric(x[c], errors="coerce")
    g = x.groupby("codigo")
    m = g.mean().reset_index().melt(id_vars="codigo", var_name="indicador", value_name="valor")
    m["n_unidades"] = m["codigo"].map(g.size())
    return m.assign(fonte="Banco Mundial EW20", ano=2019)


def horas_oit() -> pd.DataFrame:
    o = pd.read_csv(io.StringIO(ler(ILO.format("+".join(sorted(PAISES)))).decode("utf-8-sig")))
    o = o[o["classif1"].isin(["ECO_SECTOR_IND", "ECO_SECTOR_TOTAL"])]
    nome = {"ECO_SECTOR_IND": "horas_semana_industria", "ECO_SECTOR_TOTAL": "horas_semana_total"}
    return pd.DataFrame({"codigo": o["ref_area"], "fonte": "OIT ILOSTAT", "indicador": o["classif1"].map(nome),
                         "ano": o["time"], "valor": o["obs_value"], "n_unidades": 1})


def main() -> None:
    out = pd.concat([employing_workers(), horas_oit()], ignore_index=True)
    out = out[["codigo", "fonte", "indicador", "ano", "valor", "n_unidades"]].sort_values(["codigo", "indicador", "ano"])
    out.to_csv(SAIDA, index=False, lineterminator="\n")
    for f, g in out.groupby("fonte"):
        print(f"[ok] {f}: {g.codigo.nunique()} países")
    print(f"[ok] {SAIDA.relative_to(RAIZ)}: {len(out)} linhas")


if __name__ == "__main__":
    main()
