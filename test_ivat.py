"""
Teste do cálculo do IES e do IVAT (src/ivat.py): fórmulas e saídas em data/ivat/processed/.
Uso:  python test_ivat.py   (ou pytest test_ivat.py)
"""

from pathlib import Path

import numpy as np
import pandas as pd

from src import ivat as iv

OUT = Path(__file__).resolve().parent / "data" / "ivat" / "processed"


def test_formulas():
    assert iv.ngii_normalizado(1.0) == 0.5
    assert np.isclose(iv.ngii_normalizado(30.9364), 30.9364 / 31.9364)
    assert np.isclose(iv.nucleo(0.5, 0.4, 0.8), (0.5 * 0.4 * 0.8) ** (1 / 3))
    # IES setorial = L × núcleo × 1/(1+λ)
    assert np.isclose(iv.ies_setorial(0.8, 1.0, 0.5), 0.2)
    # exemplo do Anexo 7: 0,55 / 0,34 − 1 = 61,8%
    assert np.isclose(iv.ivat(0.55, 0.34), 0.6176, atol=1e-4)
    assert iv.ivat(0.3, 0.3) == 0
    assert np.isclose(iv.ajustar_tau(0.10, 0.2), 0.12)
    assert iv.ajustar_tau(0.10, 0.0) == 0.10


def test_ies_pais():
    p = pd.read_csv(OUT / "ies_pais.csv")
    assert len(p) == 30 and p.codigo.is_unique
    assert p.g_ngii.between(0, 1).all()
    v = p.dropna(subset=["ies"])
    assert v.ies.between(0, 1).all()
    assert np.allclose(v.ies, v.L * np.cbrt(v.g_ngii * v.ncii * v.nsii), atol=1e-3)
    # sem NCII (decisão de 13/12/2026: n/d, Latinobarómetro depois)
    assert p.set_index("codigo").loc[["CRI", "ZAF", "COD", "PRY", "SAU"], "ies"].isna().all()
    r = p.set_index("codigo").ressalva_ncii.fillna("")
    assert r["CHN"] and r["VNM"] and not r["BRA"]


def test_ies_setor():
    s = pd.read_csv(OUT / "ies_setor.csv")
    assert not s.duplicated(["codigo", "setor"]).any()
    assert (s.ano_setor == iv.ANO_SETOR).all()
    assert set(s[s.tipo == "tabela_7_1"].setor) == set(iv.GRUPOS_7_1)
    assert s[s.tipo == "ocde"].setor.nunique() == 45
    v = s.dropna(subset=["ies_setor"])
    assert v.ies_setor.between(0, 1).all()
    assert np.allclose(v.ies_setor, v.L_setor * v.nucleo / (1 + v.lambda_setor), atol=1e-3)


def test_matriz():
    m = pd.read_csv(OUT / "ivat_matriz.csv")
    assert not m.duplicated(["pais_a", "pais_b", "setor"]).any()
    assert (m.pais_a != m.pais_b).all()
    assert m.loc[m.ies_b == 0, "ivat"].isna().all(), "IES(B) = 0 deve dar IVAT n/d"
    assert np.isfinite(m.ivat.dropna()).all()
    ok = m[(m.ies_a >= 1e-3) & (m.ies_b >= 1e-3)]  # IES gravado com 6 casas: comparar só onde o arredondamento não pesa
    assert np.allclose(1 + ok.ivat, ok.ies_a / ok.ies_b, rtol=1e-2)
    # antissimetria multiplicativa: (1 + IVAT(A/B)) × (1 + IVAT(B/A)) = 1
    x = ok.merge(ok, left_on=["pais_a", "pais_b", "setor"], right_on=["pais_b", "pais_a", "setor"])
    assert np.allclose((1 + x.ivat_x) * (1 + x.ivat_y), 1, rtol=1e-2)
    c = pd.read_csv(OUT / "ivat_cobertura.csv")
    assert c.cobertura.dropna().between(0, 1).all()


if __name__ == "__main__":
    for f in (test_formulas, test_ies_pais, test_ies_setor, test_matriz):
        f()
        print(f"[ok] {f.__name__}")
