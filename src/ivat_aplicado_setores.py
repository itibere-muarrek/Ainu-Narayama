"""
IVAT aplicado · os 7 grupos da Tabela 7.1 · todos os pares de países com dado (20/12/2026). Chamado por src/ivat.py.

Mesma regra do setor automotivo (src/ivat_aplicado_automotivo.py; decisões do autor de 14/12/2026): o que falta a B para
operar sob os deveres que A exige da própria indústria, bloco a bloco, sem desconto, em % do custo de produção do setor.

  1. Trabalho: gap(A,B,X) de ivat_trabalhista.csv (custo dos deveres por hora; fonte comparável para 25 países).
       direto = remuneração do trabalho ÷ produção do setor em B (OCDE, 2022) × gap      (limite inferior)
       cadeia = participação do trabalho na renda de B (OIT) × conteúdo nacional do setor em B (L setorial, OCDE) × gap
  2. Automação: (VA − remuneração do trabalho) ÷ produção do setor em B × (EMTR_A − EMTR_B)  (regra única do autor, 21/12/2026: sinal nos dois sentidos)
       EMTR = média de máquinas e software (OCDE, Corporate Tax Statistics).
  IVAT = trabalho + automação, nas duas leituras.

Diferença para o automotivo: lá os encargos vêm do catálogo detalhado de deveres (4 países); aqui, de fontes comparáveis
entre 25 países (τ efetivo, férias e rescisão; sem 13º). Os dois resultados não são intercambiáveis.
Fora do cálculo: ambiente, imposto de renda, tempo de conformidade e o imposto de importação de cada setor (por isso não
há complemento na fronteira).
"""

from __future__ import annotations

import pandas as pd


def base_setor(s: pd.DataFrame, grupos: dict, ano: int) -> pd.DataFrame:
    """Por país × grupo: parte do trabalho e do capital na produção e conteúdo nacional (L setorial)."""
    s = s[s.ano == ano]
    linhas = []
    for g, (_, setores) in grupos.items():
        a = s[s.setor.isin(setores)].groupby("codigo")[["prod", "valu", "labr", "exgr", "imgr"]].sum(min_count=len(setores))
        linhas.append(a.assign(setor=g).reset_index())
    b = pd.concat(linhas, ignore_index=True)
    b = b[b["prod"] > 0]
    b["parte_trabalho"] = b.labr / b["prod"]
    b["parte_capital"] = (b.valu - b.labr) / b["prod"]
    b["L_setor"] = 1 - b.imgr / (b["prod"] - b.exgr + b.imgr)
    ok = b.parte_trabalho.between(0, 1, inclusive="right") & b.parte_capital.between(0, 1) & b.L_setor.between(0, 1)
    return b[ok].set_index(["codigo", "setor"])[["parte_trabalho", "parte_capital", "L_setor"]]


def calcular(trab: pd.DataFrame, s: pd.DataFrame, enc: pd.DataFrame, grupos: dict, ano: int) -> pd.DataFrame:
    b = base_setor(s, grupos, ano)
    e = enc.set_index("codigo")
    d = trab[["pais_a", "pais_b", "setor", "gap", "imgr_a_de_b_musd"]].rename(columns={"gap": "falta_trabalho"})
    d = d.join(b, on=["pais_b", "setor"])
    d["renda_trabalho_b"] = e.renda_trabalho_pib.reindex(d.pais_b).to_numpy() / 100
    d["falta_automacao_pp"] = (e.automacao_emtr.reindex(d.pais_a).to_numpy() - e.automacao_emtr.reindex(d.pais_b).to_numpy())
    d["trabalho_direto"] = d.parte_trabalho * d.falta_trabalho
    d["trabalho_cadeia"] = d.renda_trabalho_b * d.L_setor * d.falta_trabalho
    d["automacao"] = d.parte_capital * d.falta_automacao_pp / 100
    d["ivat_direto"] = d.trabalho_direto + d.automacao
    d["ivat_cadeia"] = d.trabalho_cadeia + d.automacao
    cols = ["pais_a", "pais_b", "setor", "falta_trabalho", "falta_automacao_pp", "parte_trabalho", "parte_capital", "L_setor",
            "renda_trabalho_b", "trabalho_direto", "trabalho_cadeia", "automacao", "ivat_direto", "ivat_cadeia", "imgr_a_de_b_musd"]
    return d.dropna(subset=["ivat_direto", "ivat_cadeia"])[cols].sort_values(["pais_a", "setor", "pais_b"]).round(6)
