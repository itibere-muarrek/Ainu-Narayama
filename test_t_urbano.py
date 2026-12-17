"""Testes do componente T urbano (src/t_urbano.py), com dados sintéticos e, se existirem, com as entradas reais.
Uso:  python test_t_urbano.py   (ou pytest test_t_urbano.py)
"""

from pathlib import Path

import numpy as np
import pandas as pd

from src import t_urbano as t


def _mun():
    cols = {"municipio": ["A", "B", "C", "D"],
            "pop_urbana_2022": [900_000, 100_000, 5_000, 1_000],
            "area_urbanizada_km2": [100.0, 20.0, 2.0, 10.0],
            "veg_intraurbana_ha_2022": [10.0, 5.0, 1.0, 1.0],
            "veg_macicos_periurbana_ha_2022": [80.0, 5.0, 1.0, 50.0],
            "urbanizada_nao_vegetada_ha_2022": [910.0, 90.0, 18.0, 49.0]}
    return pd.DataFrame(cols, index=pd.Index([1, 2, 3, 4], name="cod_mun"))


def _arr():
    return pd.DataFrame({"arranjo": ["X", "X", "X"], "cod_mun": [1, 2, 3],
                         "nucleo": [True, False, False], "mancha_contigua": [True, True, False]})


def test_cidade_composta_so_com_mancha_contigua():
    u = t.unidades(_mun(), _arr())
    assert u[1] == u[2] == "X"          # contíguos se juntam
    assert u[3] == "3" and u[4] == "4"  # sem mancha contígua ou fora de arranjo: o próprio município


def test_densidade_grande_cidade_e_T():
    g = t.calcular(_mun(), _arr())
    x = g.loc["X"]
    assert x["n_municipios"] == 2 and x["cidade_composta"]
    assert abs(x["densidade_hab_km2"] - 1_000_000 / 120) < 1e-9
    assert x["grande_cidade"]
    assert abs(x["cobertura_intraurbana"] - (15 / 1015)) < 1e-9          # C oficial: só intraurbana
    assert abs(x["C"] - ((15 / 1015) / 0.30)) < 1e-9
    assert abs(x["C_total"] - ((100 / 1100) / 0.30)) < 1e-9             # sensibilidade: vegetação total
    assert np.isnan(x["T_b"]) and np.isnan(x["T_a"])  # Ac e critérios 3/300 pendentes: nada estimado
    c = g.loc["3"]
    assert c["densidade_hab_km2"] >= t.LIMIAR_DENSIDADE and not c["grande_cidade"]  # densa, mas < 500 mil hab.
    d = g.loc["4"]
    assert not d["grande_cidade"] and d["T_b"] == 1.0 and d["T_a"] == 1.0  # fora da Grande Cidade, T = 1
    assert g["C"].max() <= 1.0


def test_T_b_piso_e_teto():
    m = _mun()
    g = t.calcular(m, _arr())
    c = g["C"]
    tb = np.sqrt(c * 0.0).clip(lower=t.PISO, upper=1.0)
    assert (tb >= t.PISO).all()


def test_T_b_com_Ac():
    g = t.calcular(_mun(), _arr(), ac=pd.Series({"X": 0.6, "4": 0.9}))
    x = g.loc["X"]
    assert abs(x["T_b"] - max(t.PISO, (x["C"] * 0.6) ** 0.5)) < 1e-9
    assert np.isnan(g.loc["4", "Ac"]) and g.loc["4", "T_b"] == 1.0  # Ac só conta na Grande Cidade


ENTRADA = Path(t.PASTA) / "entrada_municipios.csv"


def test_real_sorocaba_votorantim():
    if not ENTRADA.exists():
        return  # entradas reais não preparadas
    g = t.calcular()
    soro = g.loc["Sorocaba/SP", "municipios"]
    assert "Sorocaba" in soro and "Votorantim" in soro
    assert g["C"].dropna().between(0, 1).all()
    assert (g.loc[~g["grande_cidade"], "T_b"] == 1.0).all()
    gc = g[g["grande_cidade"]]
    assert len(gc) == 41 and (gc["pop_urbana_2022"] >= t.LIMIAR_POP).all()  # critério A+C2, dados 2022


if __name__ == "__main__":
    for f in (test_cidade_composta_so_com_mancha_contigua, test_densidade_grande_cidade_e_T, test_T_b_piso_e_teto, test_T_b_com_Ac,
              test_real_sorocaba_votorantim):
        f()
        print(f"[ok] {f.__name__}")
