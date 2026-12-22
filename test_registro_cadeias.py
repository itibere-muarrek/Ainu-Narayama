"""Cadeias estratégicas (nutrientes e energia distribuída): registro único (scripts/ivat/registro_cadeias.py)."""
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts" / "ivat"))
import registro_cadeias as rc  # noqa: E402


def test_registro():
    r, par = rc.registro()
    v = r[r.papel.isin(["referência", "comparado"])]
    assert set(rc.REFERENCIAS) <= set(v.pais) and set(v.setor) == set(rc.SETORES)
    assert set(r.status) <= {"realizado", "n/d"}
    ok = v[v.status == "realizado"]
    assert (ok.VP_SI > 1).all() and ok.ano.le(2025).all()
    assert v[v.status == "n/d"].VP_SI.isna().all()
    if len(par):
        p = par[par.status == "realizado"]
        assert np.allclose(p.aliquota, np.maximum(0, 1 - p.indice_paridade))


if __name__ == "__main__":
    test_registro()
    print("ok: registro das cadeias")
