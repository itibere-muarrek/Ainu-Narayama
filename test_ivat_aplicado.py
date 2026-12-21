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
    # regra única (21/12/2026): falta com sinal; positiva quando B cumpre menos
    assert np.allclose(d.falta_trabalho, d.custo_hora_brasil / d.custo_hora_b - 1)
    # IVAT = trabalho + automação
    assert np.allclose(d.ivat_direto, d.sobretaxa_trabalho_direta + d.sobretaxa_automacao)
    assert np.allclose(d.ivat_cadeia, d.sobretaxa_trabalho_cadeia + d.sobretaxa_automacao)
    # a leitura da cadeia nunca fica abaixo da leitura só da montagem
    assert (d[d.falta_trabalho >= 0].ivat_cadeia >= d[d.falta_trabalho >= 0].ivat_direto - 1e-9).all()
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


def test_setores():
    """IVAT aplicado nos 7 grupos (src/ivat_aplicado_setores.py)."""
    d = pd.read_csv("data/ivat/processed/ivat_aplicado_setores.csv")
    assert d.setor.nunique() == 7 and d.pais_a.nunique() >= 23 and (d.pais_a != d.pais_b).all()
    assert not d.duplicated(["pais_a", "pais_b", "setor"]).any()
    # regra única (autor, 21/12/2026): sinal nos dois sentidos; a falta de automação é antissimétrica
    assert (d.falta_automacao_pp < 0).any() and (d.falta_trabalho < 0).any()
    m = d.merge(d, left_on=["pais_a", "pais_b", "setor"], right_on=["pais_b", "pais_a", "setor"])
    assert np.allclose(m.falta_automacao_pp_x, -m.falta_automacao_pp_y, atol=1e-6)
    assert np.allclose(d.ivat_direto, d.parte_trabalho * d.falta_trabalho + d.parte_capital * d.falta_automacao_pp / 100, atol=1e-5)
    assert np.allclose(d.ivat_cadeia - d.trabalho_cadeia, d.automacao, atol=3e-6)
    # mesmas partes do setor C29 e mesmo bloco de automação do cálculo automotivo (Brasil × 3 parceiros)
    k = d[(d.pais_a == "BRA") & (d.setor == "G3_autopecas")].set_index("pais_b")
    a = ia.calcular({p: k.L_setor[p] for p in ("CHN", "USA", "ARG")}).query("setor == 'autopecas'").set_index("pais_b")
    for p, (sl, va, sl_va) in ia.SETOR.items():
        assert abs(k.parte_trabalho[p] - sl) < 1e-3 and abs(k.parte_capital[p] - va * (1 - sl_va)) < 2e-3, p
        assert abs(k.automacao[p] - a.sobretaxa_automacao[p]) < 1e-3, p


if __name__ == "__main__":
    for f in (test_regras, test_arrecadacao, test_saida, test_setores):
        f()
        print(f"[ok] {f.__name__}")
