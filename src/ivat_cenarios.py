"""
Cenários do IES e da regra do τ (decisão do autor de 13/12/2026). Chamado por src/ivat.py.

1. Fórmula do IES setorial (ies_cenarios.csv): 6 variantes = escala do NGII × fator de λ
     escala:  ngii_norm  NGII/(1+NGII)  (base)
              nstar_norm N*_Obs/(1+N*_Obs)
              ngii_teto1 min(NGII, 1)
     λ:       com 1/(1+λ(A,X)) (base) ou sem
2. Regra do τ (tau_cenarios.csv), sobre a fórmula-base e os 7 grupos da Tabela 7.1:
     τ(0)   = IVAT(A/B, X), limitado a [−teto, teto]
     τ(T+1) = τ(T) × [1 + α · gap(T)], limitado a [−teto, teto] a cada passo
     gap:   simetrico  (IES_A − IES_B) / (IES_A + IES_B), entre −1 e 1
            meta       IES_meta(X) − IES_A, IES_meta = mediana do IES do setor entre os países com IES
     convergência: gap(T) = gap(0) × (1 − c)^T  (c = 0: IES estáticos)
     α ∈ {1,0; 0,5; 0,25}; teto ∈ {sem, 100%, 50%, 25%}; c ∈ {0; 0,10; 0,25}; T ∈ {0, 1, 2, 5, 10}
   Saída por país A e grupo: τ médio sobre os parceiros B, ponderado pelas importações de A vindas de B (2024),
   e a mediana sem ponderação. Só os importadores com NTA têm comércio bilateral.
"""

from __future__ import annotations

import itertools

import numpy as np
import pandas as pd

ESCALAS = ("ngii_norm", "nstar_norm", "ngii_teto1")
GAPS = ("simetrico", "meta")
ALPHAS = (1.0, 0.5, 0.25)
TETOS = (None, 1.0, 0.5, 0.25)
CONVERGENCIAS = (0.0, 0.10, 0.25)
PERIODOS = (0, 1, 2, 5, 10)

# Cenário-base do τ (aceito pelo autor em 13/12/2026), condicional e variável: vale enquanto os IES vierem das fontes
# atuais e for revisto a cada atualização; os parâmetros podem mudar sem mudar a regra.
CENARIO_BASE = {"gap": "simetrico", "alpha": 1.0, "teto": 0.5, "convergencia": 0.10}


def escala_ngii(ngii, n_estrela, escala: str):
    if escala == "ngii_norm":
        return ngii / (1 + ngii)
    if escala == "nstar_norm":
        return n_estrela / (1 + n_estrela)
    if escala == "ngii_teto1":
        return np.minimum(ngii, 1.0)
    raise ValueError(escala)


def gap_simetrico(ies_a, ies_b):
    return (ies_a - ies_b) / (ies_a + ies_b)


def gap_meta(ies_a, ies_meta):
    return ies_meta - ies_a


def trajetoria_tau(tau0, gap0, alpha, teto, c, periodos=PERIODOS):
    """τ em cada período pedido. Vetorizado em tau0 e gap0 (arrays do mesmo tamanho)."""
    lim = np.inf if teto is None else teto
    tau = np.clip(np.asarray(tau0, float), -lim, lim)
    gap0 = np.asarray(gap0, float)
    saida = {0: tau.copy()}
    for t in range(1, max(periodos) + 1):
        gap = gap0 * (1 - c) ** (t - 1)  # gap vigente entre T−1 e T
        tau = np.clip(tau * (1 + alpha * gap), -lim, lim)
        if t in periodos:
            saida[t] = tau.copy()
    return {t: saida[t] for t in periodos}


def ies_cenarios(p: pd.DataFrame, n_estrela: pd.Series, setores: pd.DataFrame) -> pd.DataFrame:
    """IES setorial nas 6 variantes. `setores`: codigo, setor, tipo, L_setor, lambda_setor (de ies_setor.csv)."""
    base = p.set_index("codigo")
    linhas = []
    for escala, com_lambda in itertools.product(ESCALAS, (True, False)):
        g = escala_ngii(base["ngii_obs"], n_estrela.reindex(base.index), escala)
        nuc = np.cbrt(g * base["ncii"] * base["nsii"])
        t = setores.copy()
        t["escala_ngii"], t["fator_lambda"] = escala, "com" if com_lambda else "sem"
        t["nucleo"] = t["codigo"].map(nuc)
        fator = 1 / (1 + t["lambda_setor"]) if com_lambda else 1.0
        t["ies_setor"] = (t["L_setor"] * t["nucleo"] * fator).round(6)
        linhas.append(t)
    cols = ["codigo", "setor", "tipo", "escala_ngii", "fator_lambda", "nucleo", "ies_setor"]
    return pd.concat(linhas, ignore_index=True)[cols].round({"nucleo": 6})


def tau_cenarios(matriz: pd.DataFrame, ies_setor: pd.DataFrame, grupos) -> pd.DataFrame:
    """Grade de cenários do τ nos grupos da Tabela 7.1, resumida por país A e grupo."""
    m = matriz[matriz.setor.isin(grupos)].dropna(subset=["ivat"]).copy()
    meta = ies_setor.dropna(subset=["ies_setor"]).groupby("setor")["ies_setor"].median()
    m["peso"] = m["imgr_a_de_b_musd"].fillna(0)
    gaps = {"simetrico": gap_simetrico(m["ies_a"], m["ies_b"]).to_numpy(),
            "meta": gap_meta(m["ies_a"], m["setor"].map(meta)).to_numpy()}
    chave = m[["pais_a", "setor"]].reset_index(drop=True)
    peso = m["peso"].to_numpy()
    linhas = []
    for gap_nome, alpha, teto, c in itertools.product(GAPS, ALPHAS, TETOS, CONVERGENCIAS):
        traj = trajetoria_tau(m["ivat"].to_numpy(), gaps[gap_nome], alpha, teto, c)
        for t, tau in traj.items():
            d = chave.assign(tau=tau, peso=peso, tp=tau * peso)
            g = d.groupby(["pais_a", "setor"])
            r = pd.DataFrame({"tau_ponderado": g["tp"].sum() / g["peso"].sum().where(g["peso"].sum() > 0),
                              "tau_mediana": g["tau"].median(), "n_parceiros": g["tau"].size()}).reset_index()
            r["gap"], r["alpha"], r["teto"], r["convergencia"], r["T"] = gap_nome, alpha, \
                ("sem" if teto is None else teto), c, t
            linhas.append(r)
    out = pd.concat(linhas, ignore_index=True).rename(columns={"pais_a": "codigo"})
    b = CENARIO_BASE
    out["cenario_base"] = ((out.gap == b["gap"]) & (out.alpha == b["alpha"]) & (out.teto == b["teto"])
                           & (out.convergencia == b["convergencia"]))
    cols = ["codigo", "setor", "gap", "alpha", "teto", "convergencia", "T", "cenario_base", "tau_ponderado",
            "tau_mediana", "n_parceiros"]
    return out[cols].round({"tau_ponderado": 4, "tau_mediana": 4})
