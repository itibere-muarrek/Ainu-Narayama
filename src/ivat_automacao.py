"""
IVAT de automação: três medidas de automação comparáveis entre países e a decomposição do IVAT (decisão do autor de
13/12/2026). Chamado por src/ivat.py.

A razão dos IES setoriais se decompõe em três fatores:
    1 + IVAT(A/B, X) = [L(A,X)/L(B,X)] × [núcleo(A)/núcleo(B)] × [(1 + λ(B,X)) / (1 + λ(A,X))]
                        glocalização     pilares sociais          automação × trabalho
O "IVAT de automação" é só o terceiro fator menos 1. É ele que mede a isometria competitiva entre automação e
trabalho; os outros dois medem glocalização e condição social.

Medidas de λ(A, X):
  relativo  λ atual: VA por trabalhador do setor ÷ VA por trabalhador da economia do próprio país (TiM). Não é
            comparável entre países: um país com média baixa (ex.: Índia) tem λ alto em todo setor moderno.
  capital   λ = (1 − s_L) / s_L, s_L = parte do trabalho no VA do setor (LABR/VALU). Então 1/(1+λ) = s_L e o fator de
            automação é s_L(A)/s_L(B): o IVAT de automação é positivo quando B paga ao trabalho uma parte menor do
            valor que produz. s_L fora de (0, 1] é tratado como erro da fonte.
  va_usd    λ = VA por trabalhador do setor em US$ ÷ mediana do mesmo setor entre os países com dado. Comparável
            entre países, mas também capta diferenças de salário e de preço.
  robos     λ = densidade de robôs do país ÷ mediana dos países com dado, só nos setores da indústria de
            transformação (C10 a C33 e grupos G1 a G6). Fonte: IFR World Robotics (paga). Lido de
            data/ivat/raw/ifr_densidade.csv (codigo, ano, densidade) quando existir; sem o arquivo, fica n/d.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

MEDIDAS = ("relativo", "capital", "va_usd", "robos")
IFR = Path(__file__).resolve().parents[1] / "data" / "ivat" / "raw" / "ifr_densidade.csv"


def _manufatura(setor: str) -> bool:
    return (setor.startswith("C") and setor[1:3].isdigit()) or setor[:2] in {f"G{i}" for i in range(1, 7)}


def base_setorial(s: pd.DataFrame, grupos: dict, ano: int) -> pd.DataFrame:
    """Uma linha por país × setor (45 OCDE + grupos) com L, λ relativo, s_L e VA por trabalhador em US$."""
    s = s[(s.ano == ano)].copy()
    s["va_tim"] = s["valu_empn"] * s["empn"]
    tot = s[s.setor == "_T"].set_index("codigo")["valu_empn"]
    soma = ["prod", "exgr", "imgr", "valu", "labr", "empn", "va_tim"]
    linhas = [s[s.setor != "_T"][["codigo", "setor"] + soma]]
    for grupo, (_, setores) in grupos.items():
        sub = s[s.setor.isin(setores)]
        a = sub.groupby("codigo")[soma].sum(min_count=1)
        completo = sub.groupby("codigo")["empn"].count() == len(setores)
        a.loc[~completo.reindex(a.index, fill_value=False), ["empn", "va_tim", "labr"]] = np.nan
        linhas.append(a.reset_index().assign(setor=grupo))
    b = pd.concat(linhas, ignore_index=True)
    uso = b["prod"] - b["exgr"] + b["imgr"]
    b["L_setor"] = (1 - b["imgr"] / uso.where(uso > 0)).clip(0, 1)
    b["va_trab"] = b["va_tim"] / b["empn"]
    b["lambda_relativo"] = b["va_trab"] / b["codigo"].map(tot)
    b["s_L"] = b["labr"] / b["valu"].where(b["valu"] > 0)
    b.loc[~b["s_L"].between(0, 1, inclusive="right"), "s_L"] = np.nan
    return b


def lambdas(b: pd.DataFrame, robos: pd.Series | None = None) -> pd.DataFrame:
    """Acrescenta λ das quatro medidas."""
    b = b.copy()
    b["lambda_capital"] = (1 - b["s_L"]) / b["s_L"]
    med = b.groupby("setor")["va_trab"].transform("median")
    b["lambda_va_usd"] = b["va_trab"] / med
    if robos is not None and len(robos):
        rel = robos / robos.median()
        b["lambda_robos"] = np.where(b["setor"].map(_manufatura), b["codigo"].map(rel), np.nan)
    else:
        b["lambda_robos"] = np.nan
    return b


def ler_robos() -> pd.Series | None:
    if not IFR.exists():
        return None
    r = pd.read_csv(IFR)
    r = r.sort_values("ano").groupby("codigo").last()
    return r["densidade"]


def decompor(b: pd.DataFrame, nucleo: pd.Series, pares: pd.DataFrame) -> pd.DataFrame:
    """IVAT total e fatores, para cada medida, nos pares A/B × setor dados (colunas pais_a, pais_b, setor, imgr)."""
    linhas = []
    k = b.set_index(["codigo", "setor"])
    for medida in MEDIDAS:
        lam = k[f"lambda_{medida}"]
        ies = k["L_setor"] * k.index.get_level_values("codigo").map(nucleo).to_numpy() / (1 + lam)
        d = pares.copy()
        ia = pd.MultiIndex.from_frame(d[["pais_a", "setor"]])
        ib = pd.MultiIndex.from_frame(d[["pais_b", "setor"]])
        La, Lb = k["L_setor"].reindex(ia).to_numpy(), k["L_setor"].reindex(ib).to_numpy()
        la, lb = lam.reindex(ia).to_numpy(), lam.reindex(ib).to_numpy()
        na, nb = d["pais_a"].map(nucleo).to_numpy(), d["pais_b"].map(nucleo).to_numpy()
        d["medida"] = medida
        d["ies_a"], d["ies_b"] = ies.reindex(ia).to_numpy(), ies.reindex(ib).to_numpy()
        with np.errstate(divide="ignore", invalid="ignore"):
            d["fator_glocalizacao"] = La / Lb - 1
            d["fator_social"] = na / nb - 1
            d["fator_automacao"] = (1 + lb) / (1 + la) - 1
            d["ivat_total"] = d["ies_a"] / d["ies_b"] - 1
        linhas.append(d)
    out = pd.concat(linhas, ignore_index=True)
    out = out.replace([np.inf, -np.inf], np.nan)
    cols = ["pais_a", "pais_b", "setor", "medida", "ies_a", "ies_b", "ivat_total", "fator_glocalizacao",
            "fator_social", "fator_automacao", "imgr_a_de_b_musd"]
    return out[cols].round(6)


def peso_dos_fatores(d: pd.DataFrame) -> pd.DataFrame:
    """Parte da variância de ln(1 + IVAT) explicada por cada fator (covariância/variância), por medida."""
    linhas = []
    for medida, g in d.groupby("medida"):
        g = g.dropna(subset=["ivat_total", "fator_glocalizacao", "fator_social", "fator_automacao"])
        g = g[(g.ivat_total > -1) & (g.fator_glocalizacao > -1)]
        if len(g) < 10:
            continue
        y = np.log1p(g.ivat_total)
        v = y.var()
        linhas.append({"medida": medida, "n_pares": len(g),
                       **{f: round(np.log1p(g[f]).cov(y) / v, 3)
                          for f in ("fator_glocalizacao", "fator_social", "fator_automacao")}})
    return pd.DataFrame(linhas)
