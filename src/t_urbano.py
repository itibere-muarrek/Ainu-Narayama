"""
Componente T do Fator L (arquitetura urbana 3-30-300), piloto Brasil, calculado EM PARALELO: não substitui o L
atual (src/glocalizacao.py) nem o L de 5 componentes (src/l_territorial.py), onde T segue pendente.
Base: documento-base "Glocalização Urbana" do autor (dez/2026) e decisões de 15/12/2026.

Regras do autor:
  - unidade territorial: município, ou Cidade Composta = municípios de um Arranjo Populacional do IBGE cuja mancha
    urbanizada é contígua (aglomerados que se unem: São Paulo, Guarulhos, Carapicuíba...; Sorocaba–Votorantim);
  - Grande Cidade: densidade >= 800 hab./km² de área urbanizada E população urbana >= 500 mil (decisão de 15/12,
    opção A+C2; provisório);
  - T só se aplica à Grande Cidade; nas demais unidades T = 1;
  - duas formas, lado a lado:
      (a) T_a = parcela da população que cumpre 3, 30 e 300 ao mesmo tempo   -> pendente (sem fonte para 3 e 300)
      (b) T_b = √(C × Ac), C = min(1, cobertura ÷ 30%), Ac = parcela da população com espaço verde a até 300 m
          -> Ac v1 em scripts/glocalizacao_urbana/calcular_ac.py (grade do Censo 2022, OSM, linha reta)
  - piso 0,05 (como os demais componentes do L).

Proxies e fontes (marcados): densidade = população urbana 2022 (Censo, SIDRA 9923) ÷ "Áreas urbanizadas" 2022
(IBGE); cobertura (C) = vegetação intraurbana do MapBiomas C11 ÷ (intraurbana + área urbanizada não vegetada), em
2022 (decisão do autor, 16/12/2026). É vegetação, e não copa de árvores medida. A vegetação total (com maciços e
periurbana) fica só como sensibilidade (C_total, T_b_total).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PASTA = RAIZ / "data" / "glocalizacao_urbana"
LIMIAR_DENSIDADE = 800.0   # hab./km² de área urbanizada (provisório, documento-base 3)
LIMIAR_POP = 500_000      # população urbana da unidade (decisão do autor, 15/12/2026)
META_COPA = 0.30           # critério 30
PISO = 0.05
ANO = 2022


def unidades(mun: pd.DataFrame, arr: pd.DataFrame) -> pd.Series:
    """Rótulo da unidade territorial de cada município: o arranjo, se o município tem mancha contígua; senão, ele mesmo."""
    comp = arr[arr["mancha_contigua"]]
    # só é Cidade Composta se o arranjo tiver ao menos dois municípios contíguos
    n = comp.groupby("arranjo")["cod_mun"].transform("size")
    rotulo = pd.Series(comp["arranjo"].values, index=comp["cod_mun"].values)[n.values >= 2]
    u = pd.Series(mun.index.astype(str), index=mun.index)
    u.loc[u.index.intersection(rotulo.index)] = rotulo
    return u


def calcular(mun: pd.DataFrame | None = None, arr: pd.DataFrame | None = None,
             ac: pd.Series | None = None) -> pd.DataFrame:
    if mun is None:
        mun = pd.read_csv(PASTA / "entrada_municipios.csv", index_col="cod_mun")
        arq_ac = PASTA / f"ac_{ANO}.csv"  # scripts/glocalizacao_urbana/calcular_ac.py
        if ac is None and arq_ac.exists():
            ac = pd.read_csv(arq_ac, index_col="unidade")["Ac"]
    if arr is None:
        arr = pd.read_csv(PASTA / "arranjos.csv")
    v = [f"veg_intraurbana_ha_{ANO}", f"veg_macicos_periurbana_ha_{ANO}", f"urbanizada_nao_vegetada_ha_{ANO}"]
    m = mun.assign(unidade=unidades(mun, arr))
    g = m.groupby("unidade").agg(
        municipios=("municipio", lambda s: "; ".join(map(str, s))),
        n_municipios=("municipio", "size"),
        pop_urbana_2022=("pop_urbana_2022", "sum"),
        area_urbanizada_km2=("area_urbanizada_km2", "sum"),
        veg_intra=(v[0], "sum"), veg_macicos=(v[1], "sum"), nao_vegetada=(v[2], "sum"),
        veg_faltante=(v[0], lambda s: s.isna().sum()),
    )
    g["cidade_composta"] = g["n_municipios"] >= 2
    g["densidade_hab_km2"] = g["pop_urbana_2022"] / g["area_urbanizada_km2"].replace(0, np.nan)
    g["grande_cidade"] = (g["densidade_hab_km2"] >= LIMIAR_DENSIDADE) & (g["pop_urbana_2022"] >= LIMIAR_POP)

    # C oficial (decisão do autor, 16/12/2026): só a vegetação intraurbana sobre a área urbanizada
    g["cobertura_intraurbana"] = (g["veg_intra"] / (g["veg_intra"] + g["nao_vegetada"]).replace(0, np.nan)).where(
        g["veg_faltante"] == 0)
    g["C"] = (g["cobertura_intraurbana"] / META_COPA).clip(upper=1.0)
    # só sensibilidade: vegetação total do MapBiomas (inclui maciços e vegetação periurbana)
    total = g[["veg_intra", "veg_macicos", "nao_vegetada"]].sum(axis=1)
    g["cobertura_vegetal_total"] = ((g["veg_intra"] + g["veg_macicos"]) / total.replace(0, np.nan)).where(
        g["veg_faltante"] == 0)
    g["C_total"] = (g["cobertura_vegetal_total"] / META_COPA).clip(upper=1.0)
    # Ac: população a até 300 m (linha reta, proxy) de espaço verde público do OSM; só calculado nas Grandes Cidades
    g["Ac"] = (ac.reindex(g.index) if ac is not None else pd.Series(np.nan, index=g.index)).where(g["grande_cidade"])

    def forma(x: pd.Series) -> pd.Series:
        return x.clip(lower=PISO, upper=1.0).where(g["grande_cidade"], 1.0)

    g["T_b"] = forma(np.sqrt(g["C"] * g["Ac"]))
    g["T_b_total"] = forma(np.sqrt(g["C_total"] * g["Ac"]))  # só sensibilidade
    g["T_a"] = forma(pd.Series(np.nan, index=g.index))  # pendente: critérios 3 e 300
    g["situacao_T"] = np.where(
        ~g["grande_cidade"], "não é Grande Cidade: T = 1",
        np.where(g["C"].isna() | g["Ac"].isna(), "Grande Cidade: C ou Ac faltando; T pendente",
                 "Grande Cidade: T_b com proxies (vegetação MapBiomas; Ac em linha reta, OSM); T_a pendente"))
    return g.drop(columns=["veg_faltante"]).sort_values("pop_urbana_2022", ascending=False)


def main() -> None:
    g = calcular()
    g.to_csv(PASTA / f"t_urbano_{ANO}.csv", float_format="%.4f")
    gc = g[g["grande_cidade"]]
    print(len(g), "unidades;", int(g["cidade_composta"].sum()), "Cidades Compostas;", len(gc), "Grandes Cidades (",
          round(100 * gc["pop_urbana_2022"].sum() / g["pop_urbana_2022"].sum(), 1), "% da pop. urbana )")


if __name__ == "__main__":
    main()
