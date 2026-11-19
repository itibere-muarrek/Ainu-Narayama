"""
Sensibilidade do Paper 3 à troca entre quantidade e qualidade de filhos (Lee e Mason 2010, Figura 10: elasticidade do capital humano por criança
em relação à TFR de cerca de −0,9 entre 23 países, descritiva, causalidade em aberto).

Pergunta: o que acontece com a curva em J, com os empregos por criança adicional e com a razão de suporte (H5) se o gasto por criança cair quando a TFR
sobe? Hipótese de cálculo: no cenário Meta, o consumo de cada criança (idades 0 a corte dos Descendentes) é multiplicado por
    f = 1 + s·[(TFR_Meta/TFR_Tendência no ano de nascimento)^ε − 1],
com ε = elasticidade e s = parcela do consumo da criança que responde à TFR (s = 1 é o limite extremo; o paper de Lee e Mason mede só saúde e educação).
Na Tendência nada muda. ε = 0 reproduz exatamente o Paper 3 (verificado). Estudo exploratório; não inclui o ganho de renda do trabalho que o maior
capital humano traria, então o resultado é unilateral (só o lado do consumo).
Rodar da raiz:  python scripts/sensibilidade_quantidade_qualidade.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.emprego_paper3 import _cortes, _perfis, curva_j
from src.projecao import projetar, trajetoria_tfr

ELASTICIDADES = (0.0, -0.5, -0.9)
PARCELAS = (1.0, 0.5)


def calcular(iso: str, eps: float, s: float, tfr_alvo: float = 2.1, rampa: int = 25) -> dict:
    bm, tm = _cortes(iso)
    c, y = _perfis(iso)
    lcd = c - y
    meta, tend = projetar(iso, trajetoria_tfr(iso, tfr_alvo, rampa)), projetar(iso)
    pm, pt = meta.pop.sum(axis=0), tend.pop.sum(axis=0)
    anos = np.array(meta.anos)
    T = len(anos)
    r = meta.tfr / tend.tfr_onu                                  # razão da TFR no ano de nascimento (1 até 2024)
    f = np.ones((bm + 1, T))
    for a in range(bm + 1):
        for k in range(T):
            f[a, k] = 1 + s * (r[max(k - a, 0)] ** eps - 1)
    dp = pm - pt
    d_yl = np.array([(y[bm + 1:tm] * dp[bm + 1:tm, k]).sum() for k in range(T)])
    yl_t = np.array([(y[bm + 1:tm] * pt[bm + 1:tm, k]).sum() for k in range(T)])
    custo = np.array([(lcd[:bm + 1] * (f[:, k] * pm[:bm + 1, k] - pt[:bm + 1, k])).sum() for k in range(T)])
    rel = (d_yl - custo) / yl_t * 100
    cons_inc = np.array([(c[:bm + 1] * (f[:, k] * pm[:bm + 1, k] - pt[:bm + 1, k])).sum() for k in range(T)])
    cons_inc0 = np.array([(c[:bm + 1] * dp[:bm + 1, k]).sum() for k in range(T)])
    i = int(np.argmin(rel))
    pos = [k for k in range(i, T) if (rel[k:] >= 0).all()]
    idx = lambda ano: list(anos).index(ano)
    cm = np.array([(c[:bm + 1] * f[:, idx(2099)] * pm[:bm + 1, idx(2099)]).sum() + (c[bm + 1:] * pm[bm + 1:, idx(2099)]).sum()])
    sr_meta = (y * pm[:, idx(2099)]).sum() / cm[0]
    sr_tend = (y * pt[:, idx(2099)]).sum() / (c * pt[:, idx(2099)]).sum()
    return {"fundo": float(rel[i]), "ano_fundo": int(anos[i]), "ano_cruza": int(anos[pos[0]]) if pos else None, "rel": rel,
            "emp_rel_2050": float(cons_inc[idx(2050)] / cons_inc0[idx(2050)]), "emp_rel_2099": float(cons_inc[idx(2099)] / cons_inc0[idx(2099)]),
            "sr_meta_2099": float(sr_meta), "sr_tend_2099": float(sr_tend), "f_2099": float(f[0, idx(2099)])}


def tabela(isos=("ITA", "KOR", "CRI")) -> list[str]:
    ls = ["| País | ε | s | Fundo da curva em J | Ano do fundo | Cruza zero em | Empregos por criança adicional, 2050 / 2099 (Paper 3 = 100%) | Razão de suporte 2099, Meta − Tendência |", "|---|---|---|---|---|---|---|---|"]
    for iso in isos:
        for eps in ELASTICIDADES:
            for s in (PARCELAS if eps != 0 else (1.0,)):
                d = calcular(iso, eps, s)
                ls.append(f"| {iso} | {eps:+.1f} | {s:.1f} | {d['fundo']:.1f}% | {d['ano_fundo']} | {d['ano_cruza']} | {100 * d['emp_rel_2050']:.0f}% / {100 * d['emp_rel_2099']:.0f}% | "
                          f"{d['sr_meta_2099'] - d['sr_tend_2099']:+.3f} |")
    return ls


def confere_baseline(isos=("ITA", "KOR", "CRI")) -> None:
    for iso in isos:
        d, b = calcular(iso, 0.0, 1.0), curva_j(iso)
        assert abs(d["fundo"] - b.fundo_pct) < 1e-9 and d["ano_fundo"] == b.ano_fundo and d["ano_cruza"] == b.ano_cruza, iso


if __name__ == "__main__":
    confere_baseline()
    print("\n".join(tabela()))
