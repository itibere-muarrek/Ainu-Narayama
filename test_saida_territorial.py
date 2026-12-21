"""Camada 3 do IVAT: saída territorial (scripts/ivat/saida_territorial.py)."""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts" / "ivat"))
import saida_territorial as st  # noqa: E402


def test_saida():
    d = st.montar()
    p = pd.read_csv(st.POLOS)
    res = pd.read_csv(st.REG / "paridade_resumo.csv").set_index("referencia").loc["BRA"]
    assert (d.ql_setor >= st.QL_MIN).all() and len(d) == (p.ql_setor >= st.QL_MIN).sum()
    # o rateio de todas as regiões soma a arrecadação nacional; os polos ficam abaixo dela
    assert d.equalizacao_potencial_rmi.sum() <= res.arrecadacao_moeda_ref + 1e-6
    assert (d.status_pme == "n/d").all() and d.parte_pme_local.isna().all()


if __name__ == "__main__":
    test_saida()
    print("ok: saída territorial")
