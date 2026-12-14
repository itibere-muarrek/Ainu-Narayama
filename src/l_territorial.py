"""
Fator L único (Fator de Glocalização com o valor de reprodução geracional-ambiental), calculado EM PARALELO ao L atual
até a substituição no IES e na EIS (decisões do autor de 14/12/2026). Chamado por src/ivat.py.

    L = (G × A × D × T × (1 − R))^(1/5),   L ≤ 1 (penalização, nunca bônus)

  G  retenção de valor = L atual do AINU, 1 − importações/PIB (Banco Mundial)
  A  autonomia alimentar = min(1, Σ produção ÷ Σ (produção + importação − exportação)) de cereais, raízes,
     hortaliças e leguminosas (FAOSTAT FBS, último ano com os quatro)
  D  densidade nutricional (proxy) = min(1, lavoura orgânica % da lavoura ÷ 20) (FAOSTAT RL, área em ha); sem o dado
     da lavoura, a parcela orgânica da área agrícola total, marcada em fonte_D. O declínio de Davis et al. (2004) é
     fundamento, não entra no cálculo
  T  arquitetura 3-30-300 = pendente (sem fonte nacional): o L sai com "4 de 5"
  1 − R  ciclo hídrico (proxy) = esgoto doméstico tratado com segurança ÷ 100 (ODS 6.3.1), até haver EE2/EEQ

Regras: cada componente limitado a [0, 1] (1 = parâmetro de referência, ciclo fechado) e com piso PISO; média
geométrica oficial (L_unico), aritmética só como sensibilidade (L_unico_arit). Índice de alteração = 1 − L.
fator_territorial = média geométrica de A, D, T e 1 − R: entra no IVAT por setor multiplicando o L setorial
(G setorial). Escala territorial: L_nacional = Σ w_i·L_i; aqui só há dado nacional (coluna resolucao).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ARQ = RAIZ / "data" / "ivat" / "raw" / "l_territorial.csv"
PISO = 0.05
LIMIAR_ORGANICO = 20.0  # % da lavoura em que D = 1
TERRITORIAIS = ("A", "D", "T", "um_menos_R")
COMPONENTES = ("G",) + TERRITORIAIS


def _geo(comp: pd.DataFrame) -> pd.Series:
    return np.exp(np.log(comp.clip(lower=PISO)).mean(axis=1))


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


def organico(d: pd.DataFrame) -> pd.DataFrame:
    x = d[d.componente == "D"].pivot_table(index=["codigo", "ano"], columns="indicador", values="valor")
    x = x.reset_index().sort_values("ano")
    lav = x.dropna(subset=["lavoura_organica_mil_ha", "lavoura_mil_ha"]).groupby("codigo").last()
    tot = x.dropna(subset=["organico_pct_area_agricola"]).groupby("codigo").last()
    out = pd.DataFrame({"organico_pct_lavoura": 100 * lav["lavoura_organica_mil_ha"] / lav["lavoura_mil_ha"],
                        "organico_pct_area_agricola": tot["organico_pct_area_agricola"]})
    out["organico_pct"] = out["organico_pct_lavoura"].fillna(out["organico_pct_area_agricola"])
    out["fonte_D"] = np.where(out["organico_pct_lavoura"].notna(), "lavoura", "área agrícola total")
    out["ano_D"] = lav["ano"].reindex(out.index).fillna(tot["ano"].reindex(out.index))
    return out


def ultimo(d: pd.DataFrame, comp: str, nome: str) -> pd.DataFrame:
    x = d[d.componente == comp].dropna(subset=["valor"]).sort_values("ano").groupby("codigo").last()
    return pd.DataFrame({nome: x["valor"], f"ano_{comp}": x["ano"]})


def calcular(codigos, d: pd.DataFrame, L_atual: pd.Series, nucleo: pd.Series) -> pd.DataFrame:
    t = pd.DataFrame(index=pd.Index(sorted(codigos), name="codigo"))
    t = t.join(autonomia(d)).join(organico(d)).join(ultimo(d, "R", "esgoto_tratado_pct"))
    t["G"] = L_atual.reindex(t.index).clip(0, 1)
    t["D"] = (t["organico_pct"] / LIMIAR_ORGANICO).clip(upper=1)
    t["um_menos_R"] = t["esgoto_tratado_pct"] / 100
    t["T"] = np.nan
    t["n_componentes"] = t[list(COMPONENTES)].notna().sum(axis=1)
    t["componentes"] = t["n_componentes"].astype(str) + " de 5"
    t["L_unico"] = _geo(t[list(COMPONENTES)]).where(t["n_componentes"] >= 4)
    t["L_unico_arit"] = t[list(COMPONENTES)].mean(axis=1).where(t["n_componentes"] >= 4)
    n_terr = t[list(TERRITORIAIS)].notna().sum(axis=1)
    t["fator_territorial"] = _geo(t[list(TERRITORIAIS)]).where(n_terr >= 3)
    t["indice_alteracao"] = 1 - t["L_unico"]
    t["resolucao"] = "nacional (territorial não alcançada)"
    t["L_atual"] = L_atual.reindex(t.index)
    t["ies_atual"] = t["L_atual"] * nucleo.reindex(t.index)
    t["ies_L_unico"] = t["L_unico"] * nucleo.reindex(t.index)
    for c in ("ano_A", "ano_D", "ano_R"):
        t[c] = t[c].astype("Int64")
    return t.round(4).reset_index()


def ambiente_encargos(t: pd.DataFrame) -> pd.Series:
    """Bloco ambiental do Índice de Encargos (decisão 14): média geométrica de D e 1 − R, com piso."""
    k = t.set_index("codigo")
    return _geo(k[["D", "um_menos_R"]]).where(k[["D", "um_menos_R"]].notna().all(axis=1))
