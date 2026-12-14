"""
Teste do IVAT aplicado ao setor automotivo (src/ivat_aplicado_automotivo.py).
Uso:  python test_ivat_aplicado.py
"""

import numpy as np
import pandas as pd

from src import ivat_aplicado_automotivo as ia


def test_regras():
    # custo por hora dos deveres
    assert np.isclose(ia.custo_hora(0.618, 42), 1.618 / 42)
    d = ia.calcular({"CHN": 0.9, "USA": 0.9, "ARG": 0.9})
    # sem desconto: nenhuma falta negativa
    assert (d.falta_trabalho >= 0).all() and (d.falta_automacao_pp >= 0).all()
    # IVAT = trabalho + automação
    assert np.allclose(d.ivat_direto, d.sobretaxa_trabalho_direta + d.sobretaxa_automacao)
    assert np.allclose(d.ivat_cadeia, d.sobretaxa_trabalho_cadeia + d.sobretaxa_automacao)
    # a leitura da cadeia nunca fica abaixo da leitura só da montagem
    assert (d.ivat_cadeia >= d.ivat_direto - 1e-9).all()
    # mais horas no parceiro ⇒ falta maior
    k = d[d.pais_b == "CHN"].iloc[0]
    assert k.falta_trabalho_horas_pico > k.falta_trabalho


def test_saida():
    d = pd.read_csv("data/ivat/processed/ivat_aplicado_automotivo.csv")
    assert set(d.pais_b) == {"CHN", "USA", "ARG"} and set(d.setor) == {"veiculos", "autopecas"}
    assert d.ivat_cadeia.between(0, 1).all()


if __name__ == "__main__":
    for f in (test_regras, test_saida):
        f()
        print(f"[ok] {f.__name__}")
