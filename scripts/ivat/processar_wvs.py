"""
Base do IVAT · NCII (Coesão Civilizacional Intergeracional) a partir do World Values Survey, onda 7 (2017–2022), completado
pelo European Values Study, rodada 5 (2017–2021), para os países que o WVS 7 não tem (França, Itália, Polônia, Suécia).

Nenhuma das duas fontes tem API: os arquivos são baixados à mão, depois de aceitar os termos de uso.
  WVS 7  https://www.worldvaluessurvey.org/WVSDocumentationWV7.jsp  ("WVS Cross-National Wave 7", CSV)
  EVS    GESIS ZA7503, "EVS Trend File 1981-2017" (formato Stata .dta, login gratuito na GESIS); usa só a rodada 5
Os arquivos brutos não vão para o repositório (termos das duas pesquisas); só os agregados por país, gerados aqui.

Medidas (proporções ponderadas pelo peso da pesquisa; respostas negativas = não sabe/não respondeu, descartadas).
As duas pesquisas usam as mesmas perguntas e a mesma codificação (questionário integrado WVS/EVS):
                             WVS 7          EVS 5
  confianca_interpessoal     Q57 = 1        A165 = 1       ("Most people can be trusted")
  confianca_instituicoes     Q69 polícia    E069_06        média da proporção que responde 1 ou 2
                             Q70 tribunais  E069_17        ("A great deal" / "Quite a lot")
                             Q71 governo    E069_11
                             Q73 parlamento E069_07
  ncii                       média das duas, em [0, 1]   (proposta de 13/12/2026, ver docs/ivat_dicionario.md)
Perguntas do WVS 7 conferidas em 13/12/2026 contra padrões conhecidos da onda 7 (v6.0); as do EVS pelos rótulos do próprio arquivo.

Saída: data/ivat/raw/wvs_ncii.csv  (codigo, fonte, ano_pesquisa, n, confianca_interpessoal, confianca_instituicoes, ncii)
Uso:  python scripts/ivat/processar_wvs.py CAMINHO/WVS_Cross-National_Wave_7_csv_vX_X.csv [--evs CAMINHO/ZA7503_vX-X-X.dta]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src.config import PAISES  # noqa: E402

SAIDA = RAIZ / "data" / "ivat" / "raw" / "wvs_ncii.csv"
VARIAVEIS = {
    "WVS7": {"pais": "B_COUNTRY_ALPHA", "ano": "A_YEAR", "peso": "W_WEIGHT", "confianca": "Q57",
             "instituicoes": ["Q69", "Q70", "Q71", "Q73"]},
    "EVS5": {"pais": "S009", "ano": "S020", "peso": "S017", "confianca": "A165",
             "instituicoes": ["E069_06", "E069_17", "E069_11", "E069_07"], "onda": ("S002EVS", 5)},
}
# O EVS identifica o país pelo código ISO de 2 letras (Reino Unido: "GB-GBN").
ISO2 = {"AR": "ARG", "AU": "AUS", "BR": "BRA", "CD": "COD", "CL": "CHL", "CN": "CHN", "CR": "CRI", "DE": "DEU",
        "EG": "EGY", "ET": "ETH", "FR": "FRA", "GB-GBN": "GBR", "GB": "GBR", "ID": "IDN", "IN": "IND", "IR": "IRN",
        "IT": "ITA", "JP": "JPN", "KR": "KOR", "MA": "MAR", "MX": "MEX", "NG": "NGA", "PL": "POL", "PY": "PRY",
        "RU": "RUS", "SA": "SAU", "SE": "SWE", "TH": "THA", "US": "USA", "VN": "VNM", "ZA": "ZAF"}


def proporcao(serie: pd.Series, peso: pd.Series, sim: set[int]) -> float | None:
    ok = serie > 0
    if ok.sum() == 0:
        return None
    return float((peso[ok] * serie[ok].isin(sim)).sum() / peso[ok].sum())


def calcular(df: pd.DataFrame, fonte: str) -> pd.DataFrame:
    v = VARIAVEIS[fonte]
    linhas = []
    for iso, g in df.groupby(v["pais"]):
        if iso not in PAISES:
            continue
        peso = g[v["peso"]].fillna(1.0)
        ci = proporcao(g[v["confianca"]], peso, {1})
        inst = [proporcao(g[q], peso, {1, 2}) for q in v["instituicoes"]]
        inst = [x for x in inst if x is not None]
        cinst = sum(inst) / len(inst) if inst else None
        ncii = (ci + cinst) / 2 if ci is not None and cinst is not None else None
        linhas.append({"codigo": iso, "fonte": fonte, "ano_pesquisa": int(g[v["ano"]].mode().iloc[0]), "n": len(g),
                       "confianca_interpessoal": None if ci is None else round(ci, 4),
                       "confianca_instituicoes": None if cinst is None else round(cinst, 4),
                       "ncii": None if ncii is None else round(ncii, 4)})
    return pd.DataFrame(linhas)


def ler_wvs(caminho: str) -> pd.DataFrame:
    v = VARIAVEIS["WVS7"]
    return pd.read_csv(caminho, usecols=[v["pais"], v["ano"], v["peso"], v["confianca"], *v["instituicoes"]],
                       sep=None, engine="python")


def ler_evs(caminho: str) -> pd.DataFrame:
    v = VARIAVEIS["EVS5"]
    col_onda, onda = v["onda"]
    df = pd.read_stata(caminho, columns=[col_onda, v["pais"], v["ano"], v["peso"], v["confianca"], *v["instituicoes"]],
                       convert_categoricals=False)
    df = df[df[col_onda] == onda].copy()
    df[v["pais"]] = df[v["pais"]].astype(str).str.strip().map(ISO2)
    return df.dropna(subset=[v["pais"]])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wvs", help="CSV do WVS Cross-National Wave 7")
    ap.add_argument("--evs", help="Stata .dta do EVS Trend File (GESIS ZA7503): completa os países fora do WVS 7")
    a = ap.parse_args()

    out = calcular(ler_wvs(a.wvs), "WVS7")
    if a.evs:
        evs = calcular(ler_evs(a.evs), "EVS5")
        comuns = evs[evs.codigo.isin(out.codigo)]
        if not comuns.empty:  # países nas duas pesquisas: fica o WVS 7; o EVS serve de conferência
            cmp = comuns.merge(out, on="codigo", suffixes=("_evs", "_wvs"))[["codigo", "ncii_evs", "ncii_wvs"]]
            print("Conferência (países nas duas pesquisas; vale o WVS 7):\n" + cmp.to_string(index=False))
        out = pd.concat([out, evs[~evs.codigo.isin(out.codigo)]], ignore_index=True)
    out = out.sort_values("codigo")
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(SAIDA, index=False, lineterminator="\n")
    faltam = sorted(set(PAISES) - set(out.codigo))
    print(out.to_string(index=False))
    print(f"[ok] {len(out)} países em {SAIDA.relative_to(RAIZ)} · sem NCII: {', '.join(faltam) or 'nenhum'}")


if __name__ == "__main__":
    main()
