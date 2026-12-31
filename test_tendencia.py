"""src/tendencia.py tem de dar os mesmos números da home do narayama.live (dados.json), nos 33 países."""
import json
from pathlib import Path

import numpy as np

from src import tendencia as T
from src.config import COMPOSICAO_PERFIL_POR_PAIS, cortes_por_composicao
from src.projecao import n_estrela_serie

CASA = json.loads((Path(__file__).parent / "scripts/narayama_live/home/dados.json").read_text(encoding="utf-8"))["paises"]


def test_igual_a_home():
    assert len(CASA) == 33
    for i, p in CASA.items():
        assert T.ano_inicio(i) == p["inicio"], i
        cd, ca = cortes_por_composicao(COMPOSICAO_PERFIL_POR_PAIS[i])
        for res, pop, n, col in ((T.projetar_tendencia(i), np.array(p["pop"][74:]), p["tend"], 1), (T.projetar_volta(i), p["popmeta"], p["meta"], 4)):
            assert np.allclose(res.pop_total[1:] / 1000, pop[1:77], atol=1e-3), i
            s = n_estrela_serie(res)["n_estrela"]
            assert np.allclose(s[1:], n[1:77], atol=1e-3), i
            assert abs(s[0] - p["n"]) < 0.02, (i, s[0], p["n"])
            for linha in p["ciclo"]:
                k = linha[0] - 2024
                t = res.pop[:, :, k].sum(axis=0)
                assert abs(res.tfr[k] - linha[col]) < 1e-3 and abs(t[ca:].sum() / t[cd + 1 : ca].sum() - linha[col + 2]) < 1e-3, (i, linha[0])
        assert abs(T.projetar_volta(i, anos_rampa=50).pop_total[76] / 1000 - p["popb"][76]) < 1e-3, i


if __name__ == "__main__":
    test_igual_a_home()
    print("ok: 33 países iguais à home do narayama.live")
