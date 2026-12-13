"""
Base do IVAT · NCII (Coesão Civilizacional Intergeracional) a partir do World Values Survey, onda 7 (2017–2022).

O WVS não tem API: o arquivo é baixado à mão, depois de aceitar os termos de uso, em
https://www.worldvaluessurvey.org/WVSDocumentationWV7.jsp  ("WVS Cross-National Wave 7", formato CSV).
O arquivo bruto não vai para o repositório (termos do WVS); só os agregados por país, gerados por este script.

Medidas (proporções ponderadas por W_WEIGHT, respostas negativas = não sabe/não respondeu, descartadas):
  confianca_interpessoal   Q57 = 1  ("Most people can be trusted")
  confianca_instituicoes   média, entre Q69 polícia, Q70 tribunais, Q71 governo e Q73 parlamento,
                           da proporção que responde 1 ou 2 ("A great deal" / "Quite a lot")
  ncii                     média das duas, em [0, 1]   (proposta de 13/12/2026, ver docs/ivat_dicionario.md)
Conferir os números das perguntas no codebook da versão baixada antes de usar (VARIAVEIS abaixo).

Saída: data/ivat/raw/wvs_ncii.csv  (codigo, ano_pesquisa, n, confianca_interpessoal, confianca_instituicoes, ncii)
Uso:  python scripts/ivat/processar_wvs.py CAMINHO/WVS_Cross-National_Wave_7_csv_vX_X.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src.config import PAISES  # noqa: E402

SAIDA = RAIZ / "data" / "ivat" / "raw" / "wvs_ncii.csv"
VARIAVEIS = {"pais": "B_COUNTRY_ALPHA", "ano": "A_YEAR", "peso": "W_WEIGHT", "confianca": "Q57",
             "instituicoes": ["Q69", "Q70", "Q71", "Q73"]}


def proporcao(serie: pd.Series, peso: pd.Series, sim: set[int]) -> float | None:
    ok = serie > 0
    if ok.sum() == 0:
        return None
    return float((peso[ok] * serie[ok].isin(sim)).sum() / peso[ok].sum())


def calcular(df: pd.DataFrame) -> pd.DataFrame:
    v = VARIAVEIS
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
        linhas.append({"codigo": iso, "ano_pesquisa": int(g[v["ano"]].mode().iloc[0]), "n": len(g),
                       "confianca_interpessoal": None if ci is None else round(ci, 4),
                       "confianca_instituicoes": None if cinst is None else round(cinst, 4),
                       "ncii": None if ncii is None else round(ncii, 4)})
    return pd.DataFrame(linhas).sort_values("codigo")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    v = VARIAVEIS
    cols = [v["pais"], v["ano"], v["peso"], v["confianca"], *v["instituicoes"]]
    df = pd.read_csv(sys.argv[1], usecols=cols, sep=None, engine="python")
    out = calcular(df)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(SAIDA, index=False, lineterminator="\n")
    faltam = sorted(set(PAISES) - set(out.codigo))
    print(out.to_string(index=False))
    print(f"[ok] {len(out)} países em {SAIDA.relative_to(RAIZ)} · fora da onda 7: {', '.join(faltam) or 'nenhum'}")


if __name__ == "__main__":
    main()
