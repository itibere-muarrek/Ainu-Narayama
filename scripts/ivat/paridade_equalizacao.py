"""Camada 2 do IVAT (Compêndio Simplificado v9, autor, 21/12/2026): paridade e equalização a partir do registro de VP e SI.

Para cada país de referência e cada exportador que cobre as importações do setor (OCDE TiVA 2024):
  Índice de Paridade = (VP/SI) da referência ÷ (VP/SI) do concorrente
  Imputação          = Índice − 1
  Alíquota           = max(0, 1 − Índice), sobre as importações vindas do concorrente (paga pelo importador)
  Arrecadação        = alíquota × importações; deduzida das obrigações das empresas internas; recalculada todo ano
Sem VP/SI de um dos lados: n/d. Entrada: data/ivat/registro/vp_si.csv. Saídas: data/ivat/registro/paridade.csv e
paridade_resumo.csv. Uso: python scripts/ivat/paridade_equalizacao.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
REG = RAIZ / "data/ivat/registro"
LISTA = RAIZ / "data/ivat/raw/fornecedores_lista.csv"
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
import referencias_ivat as _R  # noqa: E402
REFERENCIAS = _R.referencias()   # ativos em data/ivat/registro/referencias.csv (ordem do autor, 22/12/2026)
CAMBIO_BRL_2024 = 5.3895   # R$/US$, média de 2024 (Banco Central, SGS 3698)


def calcular() -> tuple[pd.DataFrame, pd.DataFrame]:
    r = pd.read_csv(REG / "vp_si.csv")
    r = r[r.principal].set_index("pais")
    l = _R.lista()
    l = l[l.pais.isin(REFERENCIAS)].rename(columns={"pais": "referencia", "parceiro": "concorrente", "imgr_musd": "importacoes_musd"})
    d = l.copy()
    d["ano_referencia"] = d.referencia.map(r.ano)
    d["vp_si_referencia"] = d.referencia.map(r.VP_SI)
    d["ano_concorrente"] = d.concorrente.map(r.ano)
    d["vp_si_concorrente"] = d.concorrente.map(r.VP_SI)
    d["indice_paridade"] = d.vp_si_referencia / d.vp_si_concorrente
    d["imputacao"] = d.indice_paridade - 1
    d["aliquota"] = (1 - d.indice_paridade).clip(lower=0)
    d["arrecadacao_musd"] = d.aliquota * d.importacoes_musd
    d["status"] = np.where(d.indice_paridade.notna(), "realizado", "n/d")
    d["data"] = r.data.iloc[0]
    res = d.groupby("referencia").agg(importacoes_musd=("importacoes_musd", "sum"),
                                      cobertura=("parte", lambda s: s[d.loc[s.index, "status"] == "realizado"].sum()),
                                      arrecadacao_musd=("arrecadacao_musd", lambda s: s.sum(min_count=1)),
                                      concorrentes=("concorrente", "size"),
                                      com_dado=("status", lambda s: (s == "realizado").sum())).reset_index()
    res["vp_si_referencia"] = res.referencia.map(r.VP_SI)
    res["arrecadacao_moeda_ref"] = np.where(res.referencia == "BRA", res.arrecadacao_musd * CAMBIO_BRL_2024, np.nan)
    res["status"] = np.where(res.vp_si_referencia.notna(), "realizado", "n/d")
    return d.reset_index(drop=True), res


def main() -> None:
    d, res = calcular()
    d.to_csv(REG / "paridade.csv", index=False, lineterminator="\n")
    res.to_csv(REG / "paridade_resumo.csv", index=False, lineterminator="\n")
    print(res.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
