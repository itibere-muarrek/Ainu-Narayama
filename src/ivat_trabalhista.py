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
2. Falta de B diante de A (por hora):  gap(A,B) = C(A) ÷ C(B) − 1  (regra única do autor, 21/12/2026: sinal nos dois sentidos; negativo = B cumpre mais)
   TRIANGULAÇÃO DAS HORAS (decisão do autor de 14/12/2026: medir a prática real, não a lei; mesmo método para
   todos os países). data/ivat/raw/horas_triangulacao.csv reúne quatro camadas: 1 oficial, 2 auditorias de
   compradores, 3 investigações independentes (denúncias documentadas), 4 pesquisas com microdados.
     horas do país (indústria) = máximo entre a OIT e as médias das camadas 1 e 4
     horas do setor X no país   = máximo entre as horas do país e o MENOR limite inferior documentado nas camadas
                                  2 e 3 para aquele setor (conservador dentro da evidência)
   Países sem as camadas 2–4 levantadas ficam marcados (camadas_horas).
3. Sobretaxa trabalhista de A sobre B no setor X, em % do custo de produção:
     sobretaxa(A,B,X) = s_L(B,X) × gap(A,B),  s_L(B,X) = remuneração do trabalho ÷ produção do setor em B (OCDE, 2022)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ARQ = RAIZ / "data" / "ivat" / "raw" / "trabalhista.csv"
ARQ_TRI = RAIZ / "data" / "ivat" / "raw" / "horas_triangulacao.csv"
MEDIAS = ("1_oficial", "4_pesquisa")
EVIDENCIA_SETOR = ("2_auditoria", "3_investigacao")
DIAS_UTEIS = 260
TEMPO_MEDIO_CASA = 16 / 3  # média de 1, 5 e 10 anos


def painel_trabalhista(codigos, t: pd.DataFrame, tau: pd.Series, tri: pd.DataFrame | None = None) -> pd.DataFrame:
    ew = t[t.fonte.str.startswith("Banco Mundial")].pivot_table(index="codigo", columns="indicador", values="valor")
    p = pd.DataFrame(index=pd.Index(sorted(codigos), name="codigo")).join(ew)
    p["n_cidades_ew"] = t[t.fonte.str.startswith("Banco Mundial")].groupby("codigo")["n_unidades"].first()
    oit = t[t.fonte == "OIT ILOSTAT"].sort_values("ano").groupby(["codigo", "indicador"]).last()["valor"].unstack()
    hi = oit.get("horas_semana_industria", pd.Series(dtype=float)).reindex(p.index)
    ht = oit.get("horas_semana_total", pd.Series(dtype=float)).reindex(p.index)
    hl = p["jornada_dia"] * 5
    p["horas_oit"] = hi.fillna(ht)
    p["fonte_horas"] = np.where(hi.notna(), "OIT indústria", np.where(ht.notna(), "OIT total", "legal EW (×5 dias)"))
    p["horas"] = hi.fillna(ht).fillna(hl)
    p["camadas_horas"] = np.where(hi.notna() | ht.notna(), "1 (OIT)", "nenhuma: jornada legal")
    if tri is not None and len(tri):
        med = tri[(tri.setor == "industria") & tri.camada.isin(MEDIAS)].groupby("codigo")["horas_semana"].max()
        med = med.reindex(p.index)
        maior = med > p["horas"].fillna(0)
        p.loc[maior, "fonte_horas"] = "triangulação (oficial nacional/pesquisa)"
        p["horas"] = np.fmax(p["horas"], med)
        cam = tri.groupby("codigo")["camada"].apply(lambda x: " + ".join(sorted(set(x))))
        idx = cam.index.intersection(p.index)
        p.loc[idx, "camadas_horas"] = np.where(p.loc[idx, "horas_oit"].notna(), "OIT + ", "") + cam.reindex(idx)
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


def horas_setor(p: pd.DataFrame, tri: pd.DataFrame | None) -> pd.Series:
    """Horas por país × setor onde há evidência setorial (camadas 2–3): máx(horas do país, menor limite documentado)."""
    if tri is None or not len(tri):
        return pd.Series(dtype=float)
    e = tri[tri.camada.isin(EVIDENCIA_SETOR) & (tri.setor != "industria")]
    lim = e.groupby(["codigo", "setor"])["horas_semana"].min()
    hp = p.set_index("codigo")["horas"]
    return pd.Series(np.fmax(lim.to_numpy(), hp.reindex(lim.index.get_level_values(0)).to_numpy()), index=lim.index)


def sobretaxa(p: pd.DataFrame, sL: pd.Series, setores: list[str], bilateral: pd.DataFrame | None = None,
              hs: pd.Series | None = None) -> pd.DataFrame:
    k = p.set_index("codigo")
    # custo por hora de A sem o arredondamento da coluna gravada (o mesmo tratamento dado a B abaixo)
    c = ((1 + k["deveres_sobre_salario"]) / k["horas"]).reindex(k["custo_dever_hora"].dropna().index)
    pares = pd.MultiIndex.from_product([c.index, c.index], names=["pais_a", "pais_b"]).to_frame(index=False)
    pares = pares[pares.pais_a != pares.pais_b]
    out = pares.merge(pd.DataFrame({"setor": setores}), how="cross")
    # custo por hora de B no setor: com as horas setoriais triangulares, quando houver
    hb = k["horas"].reindex(out.pais_b).to_numpy()
    if hs is not None and len(hs):
        hset = hs.reindex(pd.MultiIndex.from_frame(out[["pais_b", "setor"]])).to_numpy()
        hb = np.where(np.isnan(hset), hb, hset)
        out["horas_b_setor"] = hset
    cb = (1 + k["deveres_sobre_salario"].reindex(out.pais_b).to_numpy()) / hb
    out["gap"] = c.reindex(out.pais_a).to_numpy() / cb - 1  # regra única do autor, 21/12/2026: sinal nos dois sentidos
    out["s_L_b"] = sL.reindex(pd.MultiIndex.from_frame(out[["pais_b", "setor"]])).to_numpy()
    out["sobretaxa_trabalhista"] = out["s_L_b"] * out["gap"]
    if bilateral is not None:
        imp = bilateral.rename(columns={"codigo": "pais_a", "parceiro": "pais_b", "imgr_musd": "imgr_a_de_b_musd"})
        out = out.merge(imp[["pais_a", "pais_b", "setor", "imgr_a_de_b_musd"]], on=["pais_a", "pais_b", "setor"],
                        how="left")
    return out.round(6)
