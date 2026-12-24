"""
Base do IVAT · monta os painéis processados a partir de data/ivat/raw/ e dos resultados já publicados do AINU.

Saídas (data/ivat/processed/):
  painel_pais.csv   uma linha por país (30): componentes do IES por país
      ngii_obs                       NGII_Obs (data/processed/n_index_2024.csv)
      L, lambda                      Fator L e λ do país (data/processed/indices_sistemicos_2024.csv)
      wgi_ge, wgi_rl, wgi_rq, ano_wgi  notas WGI (0–100) do último ano
      nsii                           média das três notas / 100
      confianca_interpessoal, confianca_instituicoes, ncii, ano_wvs   (data/ivat/raw/wvs_ncii.csv, se existir)
      tem_nta                        país com perfil NTA (21)
  painel_setor.csv  uma linha por país × setor × ano (OCDE TiVA/TiM)
      prod, valu, exgr, imgr          milhões de US$ correntes (parceiro = mundo)
      L_setor = 1 − imgr / (prod − exgr + imgr)      penetração de importações no uso doméstico, limitada a [0, 1]
      empn, valu_empn, labr           pessoas ocupadas (milhares), VA por pessoa ocupada (US$), remuneração do trabalho
      lambda_setor = valu_empn(setor) / valu_empn(_T)   produtividade relativa, mesma lógica do λ do país
      part_trabalho = labr / valu     participação do trabalho no valor adicionado

O IES e o IVAT são calculados depois, por src/ivat.py (python -m src.ivat).
Uso:  python scripts/ivat/montar_paineis.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src.config import PAISES  # noqa: E402
from src.nta_derivados import NOME_NTA_IVAT  # noqa: E402

RAW = RAIZ / "data" / "ivat" / "raw"
OUT = RAIZ / "data" / "ivat" / "processed"
WGI = {"GOV_WGI_GE.SC": "wgi_ge", "GOV_WGI_RL.SC": "wgi_rl", "GOV_WGI_RQ.SC": "wgi_rq"}


def painel_pais() -> pd.DataFrame:
    p = pd.DataFrame({"codigo": sorted(PAISES)}).set_index("codigo")
    n = pd.read_csv(RAIZ / "data" / "processed" / "n_index_2024.csv").set_index("codigo")
    p["ngii_obs"] = n["ngii_obs"]
    s = pd.read_csv(RAIZ / "data" / "processed" / "indices_sistemicos_2024.csv").set_index("codigo")
    p["L"], p["lambda"] = s["L"], s["lambda"]

    w = pd.read_csv(RAW / "wgi.csv")
    ult = w.groupby("codigo").ano.max().rename("ano_wgi")  # último ano com dado, por país
    w = w.merge(ult, on="codigo").query("ano == ano_wgi")
    w = w.pivot_table(index="codigo", columns="indicador", values="valor").rename(columns=WGI)
    p = p.join(w).join(ult)
    p["nsii"] = (p[list(WGI.values())].mean(axis=1, skipna=False) / 100).round(4)

    # NCII: WVS 7 / EVS 5; para quem não está em nenhum dos dois, Latinobarómetro (provisório, decisão de 14/12/2026)
    cols_ncii = ["confianca_interpessoal", "confianca_instituicoes", "ncii", "ano_pesquisa", "fonte"]
    ler = lambda f: pd.read_csv(RAW / f) if (RAW / f).exists() else pd.DataFrame(columns=["codigo", *cols_ncii])  # noqa: E731
    wvs, lb = ler("wvs_ncii.csv"), ler("latinobarometro_ncii.csv")
    if len(wvs) or len(lb):
        lb = lb.sort_values("ano_pesquisa").groupby("codigo").last().reset_index()  # onda mais recente
        v = pd.concat([wvs, lb[~lb.codigo.isin(wvs.codigo)]]).set_index("codigo")[cols_ncii]
        p = p.join(v.rename(columns={"ano_pesquisa": "ano_wvs", "fonte": "fonte_ncii"}))
    else:
        for c in ("confianca_interpessoal", "confianca_instituicoes", "ncii", "ano_wvs", "fonte_ncii"):
            p[c] = pd.NA
    p["tem_nta"] = p.index.isin(list(NOME_NTA_IVAT))
    for c in ("ano_wgi", "ano_wvs"):
        p[c] = p[c].astype("Int64")
    return p.reset_index()


def painel_setor() -> pd.DataFrame:
    o = pd.read_csv(RAW / "oecd_setores.csv")
    t = o.pivot_table(index=["codigo", "setor", "ano"], columns="medida", values="valor").reset_index()
    t.columns.name = None
    t = t.rename(columns={"PROD": "prod", "VALU": "valu", "EXGR": "exgr", "IMGR": "imgr",
                          "EMPN": "empn", "VALU_EMPN": "valu_empn", "LABR": "labr"})
    for c in ("prod", "valu", "exgr", "imgr", "empn", "valu_empn", "labr"):
        if c not in t:
            t[c] = pd.NA
    # Emprego zero no TiM = setor sem medição de emprego (ex.: CRI C28, H51): tratar como dado faltante, não produtividade zero.
    sem_emprego = ~(t["empn"] > 0)
    t.loc[sem_emprego, ["empn", "valu_empn", "labr"]] = pd.NA
    uso = t["prod"] - t["exgr"] + t["imgr"]
    t["L_setor"] = (1 - t["imgr"] / uso.where(uso > 0)).clip(0, 1).round(4)
    total = t[t.setor == "_T"].set_index(["codigo", "ano"])["valu_empn"]
    t["lambda_setor"] = (t["valu_empn"] / t.set_index(["codigo", "ano"]).index.map(total.get).astype(float)).round(4)
    t["part_trabalho"] = (t["labr"] / t["valu"].where(t["valu"] > 0)).round(4)
    cols = ["codigo", "setor", "ano", "prod", "valu", "exgr", "imgr", "L_setor", "empn", "valu_empn", "labr",
            "lambda_setor", "part_trabalho"]
    return t[cols].sort_values(["codigo", "setor", "ano"])


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    p = painel_pais()
    p.to_csv(OUT / "painel_pais.csv", index=False, lineterminator="\n")
    s = painel_setor()
    s.to_csv(OUT / "painel_setor.csv", index=False, lineterminator="\n")
    print(f"[ok] painel_pais.csv: {len(p)} países · NSII em {p.nsii.notna().sum()} · NCII em {p.ncii.notna().sum()}")
    print(f"[ok] painel_setor.csv: {len(s)} linhas · {s.codigo.nunique()} países · anos {s.ano.min()}–{s.ano.max()}"
          f" · L_setor em {s.L_setor.notna().sum()} · λ_setor em {s.lambda_setor.notna().sum()}")


if __name__ == "__main__":
    main()
