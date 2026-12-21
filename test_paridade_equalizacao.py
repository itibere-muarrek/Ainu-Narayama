"""Camada 2 do IVAT: paridade e equalização (scripts/ivat/paridade_equalizacao.py)."""
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts" / "ivat"))
import paridade_equalizacao as pe  # noqa: E402


def test_paridade():
    d, res = pe.calcular()
    ok = d[d.status == "realizado"]
    assert np.allclose(ok.aliquota, np.maximum(0, 1 - ok.indice_paridade))
    assert np.allclose(ok.indice_paridade, ok.vp_si_referencia / ok.vp_si_concorrente)
    assert d[d.status == "n/d"].aliquota.isna().all()
    b = res.set_index("referencia")
    # Brasil igual à planilha v3 (R$ 7.172 mi)
    assert b.loc["BRA", "arrecadacao_moeda_ref"] >= 7172.1 - 1   # o Vietnã entra a partir de 21/12
    assert b.loc["CRI", "status"] == "realizado"


if __name__ == "__main__":
    test_paridade()
    print("ok: paridade e equalização")
