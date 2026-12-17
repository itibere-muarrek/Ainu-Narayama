import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent / "src"))
import l_com_t as m


def test_formula():
    nac = pd.Series({"G": 0.8, "A": 1.0, "D": 0.01, "um_menos_R": 0.5, "L_unico": 0})
    esperado = np.exp(np.log([0.8, 1.0, 0.05, 0.5, 0.4]).mean())
    assert abs(m.l_unidade(nac, 0.4) - esperado) < 1e-12
    assert m.l_unidade(nac, 1.0) >= m.l_unidade(nac, 0.4)


def test_ponderacao():
    lt = pd.DataFrame({"codigo": ["XXX"], "G": [1.0], "A": [1.0], "D": [1.0], "um_menos_R": [1.0], "L_unico": [1.0]})
    tc = pd.DataFrame({"pais": ["XXX"], "pop_2020": [500], "T_b": [0.32]})
    pop = pd.DataFrame({"codigo": ["XXX"], "pop_2020": [1000]})
    r = m.calcular(lt, tc, pop).iloc[0]
    assert abs(r["L_nacional_com_T"] - (0.5 * 0.32 ** 0.2 + 0.5)) < 1e-4
    assert abs(r["T_ponderado_nacional"] - 0.66) < 1e-4


def test_real():
    m.main()
    d = pd.read_csv(Path(__file__).parent / "data/glocalizacao_urbana/l_com_t_2020.csv")
    assert set(d.codigo) == {"BRA", "CRI", "ITA", "JPN", "KOR"}
    assert (d.L_nacional_com_T <= d.L_fora_grandes_cidades + 1e-9).all()
    assert (d.L_nacional_com_T <= 1).all() and (d.pop_grandes_cidades_pct < 100).all()


for f in (test_formula, test_ponderacao, test_real):
    f()
    print("[ok]", f.__name__)
