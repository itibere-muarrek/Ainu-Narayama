"""
Teste da razão de suporte (H5 do Paper 3) contra Lee e Mason (2010, Demography 47-S, S151–S172), 2026-11-19.
Usa data/raw/_cache/hist.csv.gz (ONU 2010, fora do repositório); sem o arquivo, o teste é pulado.
Rodar da raiz do repositório:  python test_razao_suporte_lee_mason.py
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts"))

import validar_razao_suporte_lee_mason as v


def test_japao_eua_india_reproduzem_o_paper():
    if not v.HIST.exists():
        print("pulado: hist.csv.gz ausente")
        return
    _, _, out, _ = v.main()
    for iso, tol in (("JPN", 0.15), ("USA", 0.10), ("IND", 0.10)):
        a, b, ref = out[iso]
        assert abs(a - ref) <= tol, (iso, a, ref)           # perfil próprio constante, ONU 2024 contra ONU 2008 do paper
    a, _, ref = out["CHN"]
    assert a < ref                                           # a ONU 2024 projeta envelhecimento mais rápido na China que a rev. 2008 do paper (diferença conhecida)


def test_h5_meta_cai_antes_e_supera_depois():
    if not v.HIST.exists():
        print("pulado: hist.csv.gz ausente")
        return
    _, _, _, h5 = v.main()
    for iso, d in h5.items():
        assert d[2050][1] < d[2050][0] and d[2099][1] > d[2099][0], iso      # custo das crianças antes, ganho de suporte depois (curva em J)
        assert d[2099][1] < d[2024][0], iso                                   # mas a Meta não devolve a razão de suporte de hoje


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
