"""Camada 3 do IVAT (Compêndio Simplificado v9, autor, 21/12/2026): saída territorial — Brasil, calçados e vestuário.

Para cada polo (região geográfica imediata do IBGE com quociente locacional do setor ≥ QL_MIN), mostra a paridade setorial
nacional (camada 2) e a equalização potencial da localidade, com fonte e data.
  equalização potencial local = arrecadação nacional (camada 2, R$) × parte da região no emprego nacional do setor
  (rateio pelo emprego do setor; CEMPRE 2024, CNAE 14 e 15, data/territorial/bra/polos_calcados_vestuario.csv)
Parte das pequenas e médias empresas da localidade: n/d (sem dado público de porte × setor por município).
Entradas: data/ivat/registro/paridade.csv, paridade_resumo.csv, vp_si.csv. Saída: data/ivat/registro/saida_territorial_BRA_G2.csv.
Uso: python scripts/ivat/saida_territorial.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
REG = RAIZ / "data/ivat/registro"
POLOS = RAIZ / "data/territorial/bra/polos_calcados_vestuario.csv"
QL_MIN = 1.2   # "QL elevado" (v9); confirmado pelo autor em 21/12/2026, com o rateio pelo emprego do setor


def montar() -> pd.DataFrame:
    p = pd.read_csv(POLOS)
    res = pd.read_csv(REG / "paridade_resumo.csv").set_index("referencia").loc["BRA"]
    par = pd.read_csv(REG / "paridade.csv")
    par = par[(par.referencia == "BRA") & (par.status == "realizado")].sort_values("importacoes_musd", ascending=False)
    reg = pd.read_csv(REG / "vp_si.csv")
    data = reg.data.iloc[0]
    total_emp = p.emprego_setor.sum()
    s = p[p.ql_setor >= QL_MIN].copy()
    s["parte_emprego_nacional"] = s.emprego_setor / total_emp
    s["equalizacao_potencial_rmi"] = res.arrecadacao_moeda_ref * s.parte_emprego_nacional
    s["equalizacao_por_trabalhador_r"] = res.arrecadacao_moeda_ref * 1e6 / total_emp
    s["vp_si_brasil"] = res.vp_si_referencia
    top = par.head(3)
    for i, r in enumerate(top.itertuples(), start=1):
        s[f"concorrente_{i}"] = r.concorrente
        s[f"indice_paridade_{i}"] = r.indice_paridade
        s[f"aliquota_{i}"] = r.aliquota
    s["parte_pme_local"] = np.nan
    s["status_pme"] = "n/d"
    s["fonte"] = ("IVAT camadas 1 e 2 (UNIDO, Eurostat, NBS, Public Eye, BCCR, OCDE TiVA); emprego: IBGE CEMPRE 2024 (CNAE 14 e 15) "
                  "por região imediata; rateio pelo emprego do setor")
    s["data"] = data
    cols = ["regiao_imediata", "principais_municipios_do_setor", "ql_setor", "emprego_setor", "parte_emprego_nacional",
            "equalizacao_potencial_rmi", "equalizacao_por_trabalhador_r", "vp_si_brasil"] + \
           [c for i in (1, 2, 3) for c in (f"concorrente_{i}", f"indice_paridade_{i}", f"aliquota_{i}")] + \
           ["n_estrela", "tft_2022", "parte_pme_local", "status_pme", "fonte", "data"]
    return s[cols].sort_values("equalizacao_potencial_rmi", ascending=False).reset_index(drop=True)


def main() -> Path:
    d = montar()
    arq = REG / "saida_territorial_BRA_G2.csv"
    d.to_csv(arq, index=False, lineterminator="\n")
    return arq


if __name__ == "__main__":
    print(main())
