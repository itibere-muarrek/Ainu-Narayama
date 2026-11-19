"""
Teste da sensibilidade do Paper 3 à troca entre quantidade e qualidade de filhos (scripts/sensibilidade_quantidade_qualidade.py), 2026-11-19.
Rodar da raiz do repositório:  python test_sensibilidade_quantidade_qualidade.py
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts"))

import sensibilidade_quantidade_qualidade as s


def test_elasticidade_zero_reproduz_o_paper():
    s.confere_baseline()                                    # fundo, ano do fundo e ano em que cruza zero iguais aos da curva_j


def test_mais_elasticidade_reduz_custo_e_empregos_e_eleva_o_suporte():
    for iso in ("ITA", "KOR", "CRI"):
        d0, d5, d9 = (s.calcular(iso, e, 1.0) for e in (0.0, -0.5, -0.9))
        assert d0["fundo"] < d5["fundo"] < d9["fundo"] <= 0                       # curva em J menos funda
        assert d0["emp_rel_2099"] > d5["emp_rel_2099"] > d9["emp_rel_2099"] > 0  # menos consumo, logo menos empregos por criança
        assert d0["sr_meta_2099"] < d5["sr_meta_2099"] < d9["sr_meta_2099"]       # razão de suporte da Meta sobe (só o lado do consumo)
        assert s.calcular(iso, -0.9, 0.5)["fundo"] < d9["fundo"]                  # s menor aproxima do Paper 3


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
