"""Base Territorial do AINU, Brasil: a tabela de municípios está completa e coerente com os totais nacionais."""
from pathlib import Path

import pandas as pd

ARQ = Path(__file__).resolve().parent / "data" / "territorial" / "bra" / "municipios.csv"


def test_municipios():
    d = pd.read_csv(ARQ, dtype={"cod_mun": str})
    assert len(d) == 5570 and d.cod_mun.str.len().eq(7).all() and d.cod_mun.is_unique
    assert 200e6 < d.pop_2022.sum() < 206e6                      # Censo 2022: 203,1 milhões
    assert d.tft_2022.between(0, 10).all() and 1.55 < d.tft_2022.median() < 1.9
    assert set(d.vocacao) <= {"1º setor", "2º setor", "3º setor", "ambos"}
    assert abs(d.exp_total.sum() / 1e9 - 348) < 5                # exportações 2025 com município: cerca de US$ 348 bi
    sp = d[d.municipio == "São Paulo - SP"].iloc[0]
    assert sp.vocacao == "3º setor" and 11.4e6 < sp.pop_2022 < 11.5e6


if __name__ == "__main__":
    test_municipios()
    print("ok: base territorial do Brasil (5.570 municípios)")
