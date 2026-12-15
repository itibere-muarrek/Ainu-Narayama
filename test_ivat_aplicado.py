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
    # com o imposto de importação: cobra só o que falta, nunca devolve
    assert np.isclose(ia.complemento(0.30, 0.12), 0.18) and ia.complemento(0.30, 0.45) == 0
    assert (d.complemento_cadeia + d.imposto_importacao_brasil >= d.ivat_cadeia - 1e-9).all()
    assert ((d.complemento_cadeia == 0) | (d.excedente_cadeia == 0)).all()
    # mais horas no parceiro ⇒ falta maior
    k = d[d.pais_b == "CHN"].iloc[0]
    assert k.falta_trabalho_horas_pico > k.falta_trabalho


def test_arrecadacao():
    d = ia.calcular({"CHN": 0.9, "USA": 0.9, "ARG": 0.9})
    r = ia.arrecadacao_2025(d)
    bruto = ia.pd.read_csv(ia.RAIZ / "data" / "ivat" / "raw" / "importacoes_automotivo_2025.csv")
    assert len(r) == 6 and set(bruto.ano) == {2025} and r.cif_usd.sum() == bruto.cif_usd.sum()
    assert np.allclose(r.valor_brl_cadeia, r.cif_usd * r.complemento_cadeia * ia.CAMBIO_2025)
    assert (r.valor_brl_cadeia >= r.valor_brl_direto - 1e-6).all()


def test_saida():
    d = pd.read_csv("data/ivat/processed/ivat_aplicado_automotivo.csv")
    assert set(d.pais_b) == {"CHN", "USA", "ARG"} and set(d.setor) == {"veiculos", "autopecas"}
    assert d.ivat_cadeia.between(0, 1).all()


if __name__ == "__main__":
    for f in (test_regras, test_arrecadacao, test_saida):
        f()
        print(f"[ok] {f.__name__}")
