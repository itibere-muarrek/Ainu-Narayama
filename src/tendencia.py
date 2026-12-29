"""
Tendência mantida e volta a 2,1: a regra do autor (29/12/2026), a mesma da home do narayama.live, para os 30 países.

  Tendência   a TRF segue a queda medida desde o seu ponto mais alto entre 1999 e 2024, no mesmo ritmo anual. A RD Congo segue a
              queda medida no Egito desde o último ano em que o Egito tinha a fecundidade atual da RD Congo; depois, a tendência do Egito.
  Volta       começa no ano em que o N* da tendência cai abaixo de 0,71 (N_Base < 0,5) e chega ao alvo (2,1) em 25 anos; até lá, a tendência.
  População   idades, mortalidade e padrão de fecundidade por idade de 2024, sem migração.
  Teto        36,2 pessoas por hectare de terra arável (Egito, 2023): ao chegar nele a população para de crescer; quem já está acima
              fica na população de 2024. O teto reduz todas as idades na mesma proporção, sem alterar razões nem N*.

Nada aqui usa projeção da ONU: só valores medidos ou estimados até 2024. O motor com a projeção da ONU continua em src/projecao.py
(Paper 3 e validação). Conferência com a home: test_tendencia.py.
"""

from __future__ import annotations

import functools

import numpy as np
import pandas as pd

from src.config import DATA_RAW_DIR
from src.projecao import (ANO_BASE, CICLO, Resultado, _cortar, _cortar_n, _fator_sobrevivencia, _insumos, calibracao, n_estrela_serie,
                          pontos_de_virada, tfr_historico, tfr_onu)

TETO_HA = 36.2
LIMIAR_VOLTA = 0.5 ** 0.5
ANO_FIM = 2100
_LONGE = 400  # anos até onde se procura o início da volta


def ritmo(pais: str) -> tuple[int, float, float]:
    """Ano e valor do ponto mais alto da TRF de 1999 a 2024 e a razão anual dele até 2024."""
    y = {a: tfr_historico(pais, a) for a in range(1999, ANO_BASE + 1)}
    alto = max(y, key=y.get)
    return alto, y[alto], (y[ANO_BASE] / y[alto]) ** (1 / (ANO_BASE - alto))


@functools.lru_cache(maxsize=None)
def _tendencia(pais: str) -> tuple:
    n, t0 = _LONGE, float(tfr_onu(pais)[0])
    if pais != "COD":
        return tuple(t0 * ritmo(pais)[2] ** np.arange(n))
    egito = {a: tfr_historico("EGY", a) for a in range(1950, ANO_BASE + 1)}
    a0 = max(a for a, v in egito.items() if v >= t0)
    q = np.array([egito[a] for a in range(a0, ANO_BASE + 1)]) / egito[a0] * t0
    return tuple(np.concatenate([q, q[-1] * ritmo("EGY")[2] ** np.arange(1, n - len(q) + 1)]))


def tfr_tendencia(pais: str, fim: int = ANO_FIM) -> np.ndarray:
    return np.array(_tendencia(pais)[: fim - ANO_BASE + 1])


def teto(pais: str) -> float:
    """Teto da população, em milhões (nunca abaixo da população de 2024)."""
    ha = pd.read_csv(DATA_RAW_DIR / "terra_aravel_2023.csv").set_index("iso").aravel[pais]
    return max(TETO_HA * ha / 1e6, float(_insumos()[f"{pais}_pop"][:, :, 0].sum()) / 1000)


def projetar_com(pais: str, tfr: np.ndarray) -> Resultado:
    """População por sexo e idade a partir de 2024 com a trajetória de TRF dada, entradas de 2024 e sem migração."""
    ins, tfr = _insumos(), np.asarray(tfr, dtype=float)
    n = len(tfr)
    P0, m = ins[f"{pais}_pop"][:, :, :2], ins[f"{pais}_m"][:, :, 0]
    S = _fator_sobrevivencia(np.stack([m, m], axis=2))[:, :, 0]
    asfr, grupos, c0, t0 = ins[f"{pais}_asfr"][:, 0], ins["grupos_fecundidade"], calibracao(pais)[0], tfr_onu(pais)[0]
    i0 = int(ANO_BASE - ins["anos_indicadores"][0])
    b = ins[f"{pais}_births_ind"][i0 : i0 + 2]
    homens = P0[0, 0, 0] / P0[:, 0, 0].sum()
    g = P0[:, 0, 1].sum() / (0.5 * (b[0] + b[1]))

    def nasc(k: int, mulheres: np.ndarray) -> float:
        return float(c0 * sum(asfr[j] * tfr[k] / t0 / 1000.0 * mulheres[a : a + 5].sum() for j, a in enumerate(grupos)))

    pop, B, D = np.zeros((2, P0.shape[1], n)), np.zeros(n), np.zeros(n)
    pop[:, :, 0] = P = P0[:, :, 0].copy()
    B[0], D[0] = nasc(0, P[1]), (P * m).sum()
    for k in range(1, n):
        N = np.zeros_like(P)
        N[:, 1:100] = P[:, :99] * S[:, :99]
        N[:, 100] = P[:, 99] * S[:, 99] + P[:, 100] * S[:, 100]
        B[k] = nasc(k, N[1])
        x = g * 0.5 * (B[k - 1] + B[k])
        N[0, 0], N[1, 0] = x * homens, x * (1 - homens)
        pop[:, :, k] = P = N
        D[k] = (P * m).sum()
    f = np.minimum(1.0, teto(pais) * 1000 / pop.sum(axis=(0, 1)))
    onu = np.full(n, np.nan)
    return Resultado(pais, np.arange(ANO_BASE, ANO_BASE + n), pop * f, B * f, D * f, tfr, onu, "zero")


@functools.lru_cache(maxsize=None)
def ano_inicio(pais: str) -> int | None:
    """Ano em que o N* da tendência cai abaixo de 0,71: é quando começa a volta."""
    n = n_estrela_serie(projetar_com(pais, np.array(_tendencia(pais)[:200])))["n_estrela"]
    return next((ANO_BASE + k for k, v in enumerate(n) if v < LIMIAR_VOLTA), None)


def tfr_volta(pais: str, alvo: float = 2.1, anos_rampa: int = CICLO, fim: int = ANO_FIM) -> np.ndarray:
    t, a = tfr_tendencia(pais, fim), ano_inicio(pais)
    if a is not None and a <= fim:
        c = a - ANO_BASE
        t[c:] = t[c] + (alvo - t[c]) * np.minimum(1, np.arange(len(t) - c) / float(anos_rampa))
    return t


def projetar_tendencia(pais: str, fim: int = ANO_FIM) -> Resultado:
    return projetar_com(pais, tfr_tendencia(pais, fim))


def projetar_volta(pais: str, alvo: float = 2.1, anos_rampa: int = CICLO, fim: int = ANO_FIM) -> Resultado:
    return projetar_com(pais, tfr_volta(pais, alvo, anos_rampa, fim))


def simular(pais: str, tfr_alvo: float, anos_rampa: int = CICLO, composicao: dict | None = None, horizonte: int = 2074) -> dict:
    """Atalho para a página de simulação: cenário (volta da TFR ao alvo) e base (tendência mantida)."""
    cen, bas = projetar_volta(pais, tfr_alvo, anos_rampa), projetar_tendencia(pais)
    n_cen, n_bas = n_estrela_serie(cen, composicao), n_estrela_serie(bas, composicao)
    corte = horizonte - ANO_BASE + 1
    return {
        "cenario": cen, "base": bas, "n_cenario": n_cen, "n_base": n_bas, "horizonte_idx": corte,
        "virada_cenario": pontos_de_virada(_cortar(cen, corte), _cortar_n(n_cen, corte)),
        "virada_base": pontos_de_virada(_cortar(bas, corte), _cortar_n(n_bas, corte)),
    }


def populacao_2074(pais: str) -> dict:
    """P_tendência e P_eq da Tabela Geracional: população de 2074, em milhões, na tendência mantida e na volta a 2,1."""
    k = 2074 - ANO_BASE
    return {"p_tendencia": float(projetar_tendencia(pais, 2074).pop_total[k] / 1000), "p_eq": float(projetar_volta(pais, fim=2074).pop_total[k] / 1000), "ano_eq": 2074}
