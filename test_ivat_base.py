"""
Teste da base do IVAT (data/ivat/): estrutura, cobertura e faixas dos valores. Roda no robô do dia 6 antes do pedido de autorização.
Uso:  python test_ivat_base.py
"""

from pathlib import Path

import pandas as pd

from src.config import PAISES
from src.nta_derivados import NOME_NTA_IVAT

RAIZ = Path(__file__).resolve().parent
RAW, OUT = RAIZ / "data" / "ivat" / "raw", RAIZ / "data" / "ivat" / "processed"


def test_painel_pais():
    p = pd.read_csv(OUT / "painel_pais.csv")
    assert sorted(p.codigo) == sorted(PAISES), "painel_pais deve ter os 30 países do AINU"
    assert p.codigo.is_unique
    assert p.nsii.dropna().between(0, 1).all(), "NSII fora de [0, 1]"
    assert p.nsii.notna().sum() >= 28, "NSII deveria existir para quase todos os 30 países"
    assert p.ncii.dropna().between(0, 1).all(), "NCII fora de [0, 1]"
    assert p.tem_nta.sum() == len(NOME_NTA_IVAT)


def test_painel_setor():
    s = pd.read_csv(OUT / "painel_setor.csv")
    assert not s.duplicated(["codigo", "setor", "ano"]).any()
    assert s.L_setor.dropna().between(0, 1).all(), "L_setor fora de [0, 1]"
    assert (s.lambda_setor.dropna() > 0).all()
    assert s[s.setor == "_T"].lambda_setor.dropna().round(6).eq(1).all(), "λ do total da economia deve ser 1"
    faltam = sorted(set(NOME_NTA_IVAT) - set(s.codigo))
    assert not faltam, f"países com NTA sem dados setoriais: {faltam}"


def test_bilateral():
    b = pd.read_csv(RAW / "oecd_bilateral.csv")
    assert set(b.codigo) == set(NOME_NTA_IVAT), "bilateral deve cobrir os 21 países com NTA"
    assert b.ano.nunique() == 1
    assert (b.codigo != b.parceiro).all()
    assert (b.imgr_musd >= 0).all()


if __name__ == "__main__":
    for nome, f in list(globals().items()):
        if nome.startswith("test_") and callable(f):
            f()
            print("ok ", nome)
