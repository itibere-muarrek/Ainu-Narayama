"""
Base do IVAT · NCII pelo Latinobarómetro para os países do AINU sem WVS 7 nem EVS 5 (Costa Rica e Paraguai).
Decisão do autor de 14/12/2026: Latinobarómetro 2015 como NCII PROVISÓRIO, até baixar a onda de 2018 ou 2020
(contemporânea do WVS 7 na América Latina).

Mesma regra do WVS (scripts/ivat/processar_wvs.py): proporções ponderadas pelo peso da pesquisa (wt), respostas
negativas (não sabe, não respondeu) descartadas.
  confianca_interpessoal = proporção "Most people can be trusted"
  confianca_instituicoes = média das proporções que confiam "muito" ou "algo" (1, 2) na polícia, no Judiciário, no
                           governo e no Congresso
  ncii = média das duas

Microdados: Corporación Latinobarómetro (www.latinobarometro.org), download manual; a redistribuição é proibida, só
os agregados vão para o repositório. Os arquivos .dta ficam fora do repositório.
Saída: data/ivat/raw/latinobarometro_ncii.csv
Uso:   python scripts/ivat/processar_latinobarometro.py CAMINHO_DO_DTA_EM_INGLES --onda 2015
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "data" / "ivat" / "raw" / "latinobarometro_ncii.csv"
PAISES = {188: "CRI", 600: "PRY"}  # só os países do AINU sem WVS 7 nem EVS 5
VARIAVEIS = {
    2015: {"peso": "wt", "confianca": "P15STGBS", "instituicoes": ["P16TGB_B", "P16ST_H", "P16ST_G", "P16ST_F"]},
}


def proporcao(serie: pd.Series, peso: pd.Series, sim: set[int]) -> float:
    ok = serie > 0
    return float((peso[ok] * serie[ok].isin(sim)).sum() / peso[ok].sum())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dta")
    ap.add_argument("--onda", type=int, default=2015)
    a = ap.parse_args()
    v = VARIAVEIS[a.onda]
    cols = ["idenpa", v["peso"], v["confianca"], *v["instituicoes"]]
    d = pd.read_stata(a.dta, columns=cols, convert_categoricals=False)
    linhas = []
    for cod, g in d[d.idenpa.isin(list(PAISES))].groupby("idenpa"):
        w = g[v["peso"]].fillna(1.0)
        ci = proporcao(g[v["confianca"]], w, {1})
        inst = sum(proporcao(g[q], w, {1, 2}) for q in v["instituicoes"]) / len(v["instituicoes"])
        linhas.append({"codigo": PAISES[cod], "fonte": f"LB{a.onda}", "ano_pesquisa": a.onda, "n": len(g),
                       "confianca_interpessoal": round(ci, 4), "confianca_instituicoes": round(inst, 4),
                       "ncii": round((ci + inst) / 2, 4)})
    out = pd.DataFrame(linhas)
    if SAIDA.exists():  # mantém outras ondas já processadas
        ant = pd.read_csv(SAIDA)
        out = pd.concat([ant[ant.fonte != f"LB{a.onda}"], out], ignore_index=True)
    out.sort_values(["codigo", "ano_pesquisa"]).to_csv(SAIDA, index=False, lineterminator="\n")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
