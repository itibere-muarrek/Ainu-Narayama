"""
L territorial (Simetria Reprodutiva Homem-Meio-ambiente), calculado AO LADO do L atual (decisão do autor de
14/12/2026). Não substitui o L do AINU (1 − importações/PIB) nem o L setorial do IVAT. Chamado por src/ivat.py.

Fórmula proposta pelo autor:  L_terr = (A × D × T × (1 − R))^(1/4), componentes em [0, 1].
Componentes com dado:
  A = min(1, Σ produção / Σ (produção + importação − exportação)) de cereais, raízes, hortaliças e leguminosas
      (FAOSTAT FBS, último ano comum): autonomia alimentar em staples
  D = min(1, área orgânica % da área agrícola / 20) (FAOSTAT RL): proxy de densidade nutricional (só a parte
      orgânica; o declínio de Davis et al., 2004, não existe por país)
  1 − R = esgoto doméstico tratado com segurança / 100 (ODS 6.3.1): proxy de fechamento do ciclo hídrico; mede
      tratamento, não a remoção de hormônios (EE2)
  T = pendente (3-30-300 sem fonte nacional comparável)
Com T ausente, L_terr é a média geométrica dos componentes disponíveis (n_componentes registrado), cada um com piso
PISO para que um componente zero não zere o índice. L_terr_arit (média aritmética) é a alternativa de sensibilidade.

Princípios do autor (14/12/2026):
  - L é multiplicador de penalização, nunca de bonificação: cada componente é limitado a 1 (o parâmetro de
    referência = ciclo fechado) e L ≤ 1. L = 1 só quando todos os parâmetros são atendidos.
  - Índice de alteração = 1 − L (0 = harmonização plena).
  - Escala territorial: L é da unidade onde a URSS opera (cidade, região, bacia); L_nacional = Σ w_i·L_i, com w_i =
    parcela da população (ou da coorte formadora). Aqui só há dado nacional: coluna resolucao.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ARQ = RAIZ / "data" / "ivat" / "raw" / "l_territorial.csv"
PISO = 0.05
LIMIAR_ORGANICO = 20.0  # % da área agrícola em que D = 1
COMPONENTES = ("A", "D", "T", "um_menos_R")


def autonomia(d: pd.DataFrame) -> pd.DataFrame:
    a = d[d.componente == "A"].copy()
    a[["item", "elem"]] = a.indicador.str.rsplit("_", n=1, expand=True)
    p = a.pivot_table(index=["codigo", "ano", "item"], columns="elem", values="valor", aggfunc="sum").fillna(0)
    p = p.groupby(["codigo", "ano"]).sum()
    p["n_itens"] = a.groupby(["codigo", "ano"]).item.nunique()
    p = p[p.n_itens == a.item.nunique()]  # só anos com os quatro grupos
    p["ssr"] = p["producao"] / (p["producao"] + p["importacao"] - p["exportacao"])
    u = p.reset_index().sort_values("ano").groupby("codigo").last()
    return pd.DataFrame({"ssr_staples": u["ssr"], "ano_A": u["ano"], "A": u["ssr"].clip(upper=1)})


def ultimo(d: pd.DataFrame, comp: str, nome: str) -> pd.DataFrame:
    x = d[d.componente == comp].dropna(subset=["valor"]).sort_values("ano").groupby("codigo").last()
    return pd.DataFrame({nome: x["valor"], f"ano_{comp}": x["ano"]})


def calcular(codigos, d: pd.DataFrame, L_atual: pd.Series, nucleo: pd.Series) -> pd.DataFrame:
    t = pd.DataFrame(index=pd.Index(sorted(codigos), name="codigo"))
    t = t.join(autonomia(d)).join(ultimo(d, "D", "organico_pct")).join(ultimo(d, "R", "esgoto_tratado_pct"))
    t["D"] = (t["organico_pct"] / LIMIAR_ORGANICO).clip(upper=1)
    t["um_menos_R"] = t["esgoto_tratado_pct"] / 100
    t["T"] = np.nan
    comp = t[list(COMPONENTES)]
    t["n_componentes"] = comp.notna().sum(axis=1)
    com_piso = comp.clip(lower=PISO)
    t["L_terr"] = np.exp(np.log(com_piso).mean(axis=1)).where(t["n_componentes"] >= 3)
    t["L_terr_arit"] = comp.mean(axis=1).where(t["n_componentes"] >= 3)
    # Princípios do autor (14/12/2026): L é penalização, nunca bônus (L ≤ 1); índice de alteração = 1 − L;
    # o L é territorial (L_nacional = Σ w_i·L_i); com dado só nacional, a resolução territorial não foi alcançada.
    t["indice_alteracao"] = 1 - t["L_terr"]
    t["resolucao"] = "nacional (territorial não alcançada)"
    t["L_atual"] = L_atual.reindex(t.index)
    t["ies_atual"] = t["L_atual"] * nucleo.reindex(t.index)
    t["ies_terr"] = t["L_terr"] * nucleo.reindex(t.index)
    for c in ("ano_A", "ano_D", "ano_R"):
        t[c] = t[c].astype("Int64")
    return t.round(4).reset_index()
