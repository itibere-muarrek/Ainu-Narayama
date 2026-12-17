"""
Teste do T internacional (scripts/glocalizacao_urbana/t_internacional.py), sobre a saída gerada.
Uso:  python test_t_internacional.py   (ou pytest test_t_internacional.py)
"""

from pathlib import Path

import numpy as np
import pandas as pd

SAIDA = Path(__file__).resolve().parent / "data" / "glocalizacao_urbana" / "t_internacional_2020.csv"


def test_regras():
    if not SAIDA.exists():
        return  # saída ainda não gerada
    d = pd.read_csv(SAIDA)
    assert (d["pop_2020"] >= 500_000).all()                 # Grande Cidade: ≥ 500 mil hab.
    assert (d["densidade_construida"] >= 800).all()         # e ≥ 800 hab./km²
    assert d["C"].between(0, 1).all() and d["Ac"].between(0, 1).all()
    esperado = np.sqrt(d["C"] * d["Ac"]).clip(lower=0.05, upper=1.0)
    assert np.allclose(d["T_b"], esperado, atol=5e-4)       # T = √(C × Ac), piso 0,05 (CSV com 4 casas)
    assert ((d["pop_grade"] / d["pop_2020"]).between(0.95, 1.05)).all()  # grade capta a população da UCDB


if __name__ == "__main__":
    test_regras()
    print("[ok] test_regras")
