"""IVAT · planilhas do setor G2: o Brasil confere com a base do IVAT (Tabela 7.1-B/C da EcoPol)."""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent
P = RAIZ / "data" / "ivat" / "processed"


def test_planilhas():
    for x in ("BRA", "ITA", "JPN", "KOR", "CRI", "DEU"):
        d = pd.read_csv(P / "planilhas" / f"ivat_{x}_G2_vestuario.csv")
        assert d.pais.iloc[0] == x and d.parte_importacoes.iloc[1:].sum() >= 0.89 and d.parte_importacoes.iloc[1:].is_monotonic_decreasing
    b = pd.read_csv(P / "planilhas" / "ivat_BRA_G2_vestuario.csv").set_index("pais")
    a = pd.read_csv(P / "ivat_aplicado_setores.csv"); a = a[(a.pais_a == "BRA") & (a.setor == "G2_vestuario")].set_index("pais_b")
    comum = b.index.intersection(a.index)
    assert len(comum) >= 7
    assert (b.loc[comum, "trabalho_direto"] - a.loc[comum, "trabalho_direto"]).abs().max() < 1e-4
    assert (b.loc[comum, "automacao"] - a.loc[comum, "automacao"]).abs().max() < 1e-4
    # fórmula v2: Brasil × China, Itália e EUA iguais ao cálculo de 21/12 (ivat_BRA_G2_recalculado.csv)
    r = pd.read_csv(P / "planilhas" / "ivat_BRA_G2_recalculado.csv").set_index("país")
    for n, c in (("China", "CHN"), ("Itália", "ITA"), ("Estados Unidos", "USA")):
        assert abs(b.loc[c, "ivat_v2"] - r.loc[n, "IVAT_final"]) < 2e-3, c
    assert (b.loc[comum, "falta_trabalho"] - a.loc[comum, "falta_trabalho"]).abs().max() < 1e-4


if __name__ == "__main__":
    test_planilhas()
    print("ok: planilhas do IVAT no setor G2 (6 países); Brasil igual à base")
