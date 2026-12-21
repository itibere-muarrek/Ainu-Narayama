"""Camada 1 do IVAT: registro de VP e SI (scripts/ivat/registro_vp_si.py)."""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts" / "ivat"))
import registro_vp_si as r  # noqa: E402


def test_registro():
    d = r.montar()
    p = d[d.principal]
    assert set(r.REFERENCIAS) <= set(p.pais) and not p.pais.duplicated().any()
    assert set(d.status) <= {"realizado", "n/d", "simulação"}
    ok = d[d.status == "realizado"]
    assert (ok.VP_SI > 1).all() and ok.ano.le(2025).all()
    assert (d[d.status == "n/d"].VP_SI.isna()).all()
    b = p.set_index("pais")
    assert abs(b.loc["BRA", "VP_SI"] - 6.2795) < 1e-3 and abs(b.loc["CHN", "VP_SI"] - 8.2023) < 1e-3
    assert b.loc["CRI", "status"] == "realizado" and b.loc["VNM", "status"] == "realizado"


if __name__ == "__main__":
    test_registro()
    print("ok: registro VP/SI")
