"""
IVAT, taxa aplicada · bloco trabalhista (decisões do autor de 14/12/2026). Chamado por src/ivat.py.

Parâmetro: os deveres trabalhistas que o país A exige da própria indústria. O produtor de fora (país B) paga, no bloco
trabalhista, o que falta para operar sob as mesmas condições; o que B já cumpre na origem é crédito integral; sem
desconto quando B cumpre mais (decisão 8). Base comum: % do custo de produção do setor (decisão 9).

1. Custo dos deveres por hora de trabalho, sem o salário (só os deveres), por país c:
     C(c) = [1 + τ(c) + férias(c) + rescisão(c) + 13º(c)] ÷ horas(c)
   τ          τ efetivo: contribuições sociais + folha ÷ renda do trabalho (encargos_pais.csv)
   férias     dias de férias pagas ÷ 260 dias úteis do ano (EW20)
   rescisão   (aviso prévio + indenização, em semanas de salário, média de 1, 5 e 10 anos de casa) ÷ (52 × 16/3):
              o custo da dispensa espalhado pelo tempo médio de casa do caso-padrão (5,3 anos); limite superior,
              pois supõe dispensa ao fim desse tempo
   13º        pendente (sem fonte gratuita comparável): 0 para todos, marcado
   horas      horas semanais efetivamente trabalhadas na indústria (OIT); sem o dado, total da economia; sem ele,
              jornada legal = jornada diária × 5 (EW20); coluna fonte_horas
2. Falta de B diante de A (por hora):  gap(A,B) = max(0, C(A) ÷ C(B) − 1)
3. Sobretaxa trabalhista de A sobre B no setor X, em % do custo de produção:
     sobretaxa(A,B,X) = s_L(B,X) × gap(A,B),  s_L(B,X) = remuneração do trabalho ÷ produção do setor em B (OCDE, 2022)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ARQ = RAIZ / "data" / "ivat" / "raw" / "trabalhista.csv"
DIAS_UTEIS = 260
TEMPO_MEDIO_CASA = 16 / 3  # média de 1, 5 e 10 anos


def painel_trabalhista(codigos, t: pd.DataFrame, tau: pd.Series) -> pd.DataFrame:
    ew = t[t.fonte.str.startswith("Banco Mundial")].pivot_table(index="codigo", columns="indicador", values="valor")
    p = pd.DataFrame(index=pd.Index(sorted(codigos), name="codigo")).join(ew)
    p["n_cidades_ew"] = t[t.fonte.str.startswith("Banco Mundial")].groupby("codigo")["n_unidades"].first()
    oit = t[t.fonte == "OIT ILOSTAT"].sort_values("ano").groupby(["codigo", "indicador"]).last()["valor"].unstack()
    hi = oit.get("horas_semana_industria", pd.Series(dtype=float)).reindex(p.index)
    ht = oit.get("horas_semana_total", pd.Series(dtype=float)).reindex(p.index)
    hl = p["jornada_dia"] * 5
    p["horas"] = hi.fillna(ht).fillna(hl)
    p["fonte_horas"] = np.where(hi.notna(), "OIT indústria", np.where(ht.notna(), "OIT total", "legal EW (×5 dias)"))
    p["tau"] = tau.reindex(p.index)
    p["ferias"] = p["ferias_dias"] / DIAS_UTEIS
    p["rescisao"] = (p["aviso_semanas"] + p["indenizacao_semanas"]) / (52 * TEMPO_MEDIO_CASA)
    p["decimo_terceiro"] = 0.0
    p["obs_13"] = "pendente: sem fonte comparável"
    p["deveres_sobre_salario"] = p[["tau", "ferias", "rescisao", "decimo_terceiro"]].sum(axis=1, min_count=4)
    p["custo_dever_hora"] = (1 + p["deveres_sobre_salario"]) / p["horas"]
    return p.round(4).reset_index()


def participacao_trabalho_setor(s: pd.DataFrame, grupos: dict, ano: int) -> pd.Series:
    s = s[s.ano == ano]
    linhas = [s[s.setor != "_T"][["codigo", "setor", "labr", "prod"]]]
    for g, (_, setores) in grupos.items():
        a = s[s.setor.isin(setores)].groupby("codigo")[["labr", "prod"]].sum(min_count=len(setores)).reset_index()
        linhas.append(a.assign(setor=g))
    b = pd.concat(linhas, ignore_index=True)
    b["s_L"] = b["labr"] / b["prod"].where(b["prod"] > 0)
    b.loc[~b["s_L"].between(0, 1, inclusive="right"), "s_L"] = np.nan
    return b.set_index(["codigo", "setor"])["s_L"]


def sobretaxa(p: pd.DataFrame, sL: pd.Series, setores: list[str], bilateral: pd.DataFrame | None = None) -> pd.DataFrame:
    c = p.set_index("codigo")["custo_dever_hora"].dropna()
    pares = pd.MultiIndex.from_product([c.index, c.index], names=["pais_a", "pais_b"]).to_frame(index=False)
    pares = pares[pares.pais_a != pares.pais_b]
    pares["gap"] = (c.reindex(pares.pais_a).to_numpy() / c.reindex(pares.pais_b).to_numpy() - 1).clip(min=0)
    out = pares.merge(pd.DataFrame({"setor": setores}), how="cross")
    out["s_L_b"] = sL.reindex(pd.MultiIndex.from_frame(out[["pais_b", "setor"]])).to_numpy()
    out["sobretaxa_trabalhista"] = out["s_L_b"] * out["gap"]
    if bilateral is not None:
        imp = bilateral.rename(columns={"codigo": "pais_a", "parceiro": "pais_b", "imgr_musd": "imgr_a_de_b_musd"})
        out = out.merge(imp[["pais_a", "pais_b", "setor", "imgr_a_de_b_musd"]], on=["pais_a", "pais_b", "setor"],
                        how="left")
    return out.round(6)
