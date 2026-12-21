"""
IVAT · planilha de um país num setor: as regras de produção do país ao lado das regras dos países que exportam para ele.

Uma planilha por país e por setor (decisão do autor). Linhas: o país e os exportadores que, em ordem de valor, cobrem 90% das
importações dele no setor (OCDE, TiVA, 2024). Colunas, no formato da Tabela 7.1-C do Anexo 7 da EcoPol, mais o setor:
  parte nas importações · horas por semana · encargos sobre o salário (contribuições e folha, férias, aviso e indenização)
  · falta diante do país (trabalho) · carga sobre máquinas e software (EMTR) · falta de automação (p.p.)
  · IVAT aplicado no setor, leitura direta e da cadeia (% do custo de produção)
Mesmas fontes e funções da base do IVAT (src/ivat_trabalhista.py, src/ivat_encargos.py, src/ivat_aplicado_setores.py); os
exportadores de fora dos 30 países do AINU vêm de scripts/ivat/coletar_fornecedores.py. Sem dado: n/d.
Uso: python -m src.ivat_planilha
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from src import ivat_aplicado_setores as aps
from src import ivat_encargos as enc
from src import ivat_trabalhista as tr
from src.ivat import ANO_SETOR, GRUPOS_7_1

RAIZ = Path(__file__).resolve().parents[1]
RAW, OUT = RAIZ / "data" / "ivat" / "raw", RAIZ / "data" / "ivat" / "processed"
SETOR = "G2_vestuario"


def setores(arq: Path) -> pd.DataFrame:
    """Mesma transformação de scripts/ivat/montar_paineis.py (painel_setor)."""
    t = pd.read_csv(arq).pivot_table(index=["codigo", "setor", "ano"], columns="medida", values="valor").reset_index()
    t = t.rename(columns={"PROD": "prod", "VALU": "valu", "EXGR": "exgr", "IMGR": "imgr", "EMPN": "empn", "VALU_EMPN": "valu_empn", "LABR": "labr"})
    for c in ("prod", "valu", "exgr", "imgr", "empn", "valu_empn", "labr"):
        if c not in t: t[c] = np.nan
    # emprego zero no TiM = setor sem medição de emprego (regra da base); emprego ausente com remuneração publicada (Bangladesh, Camboja) mantém a remuneração
    t.loc[t["empn"].eq(0), ["empn", "valu_empn", "labr"]] = np.nan
    return t


def montar() -> dict[str, pd.DataFrame]:
    lista = pd.read_csv(RAW / "fornecedores_lista.csv")
    paises = sorted(set(lista.pais) | {p for p in lista.parceiro if re.fullmatch(r"[A-Z]{3}", p)})
    base_enc = pd.read_csv(OUT / "encargos_pais.csv").set_index("codigo")
    # fontes nacionais oficiais para quem a OCDE não publica (data/ivat/raw/fornecedores_encargos_nacionais.csv, com página e endereço)
    nac = pd.read_csv(RAW / "fornecedores_encargos_nacionais.csv")[["codigo", "bloco", "indicador", "ano", "valor"]]
    enc_f = pd.concat([pd.read_csv(RAW / "fornecedores_encargos.csv"), nac], ignore_index=True)
    novos_enc = enc.painel_encargos([p for p in paises if p not in base_enc.index], enc_f,
                                    pd.read_csv(RAW / "wgi.csv")).set_index("codigo")
    pe = pd.concat([base_enc, novos_enc[[c for c in novos_enc.columns if c in base_enc.columns]]])
    pe = pe[~pe.index.duplicated()].reindex(paises)
    t = pd.concat([pd.read_csv(RAW / "trabalhista.csv"), pd.read_csv(RAW / "fornecedores_trabalhista.csv")], ignore_index=True)
    tri = pd.read_csv(tr.ARQ_TRI) if tr.ARQ_TRI.exists() else None
    pt = tr.painel_trabalhista(paises, t, pe["tau_efetivo"], tri)
    s = pd.concat([setores(RAW / "oecd_setores.csv"), setores(RAW / "fornecedores_setores.csv")], ignore_index=True).drop_duplicates(["codigo", "setor", "ano"])
    g = {SETOR: GRUPOS_7_1[SETOR]}
    sL = tr.participacao_trabalho_setor(s, g, ANO_SETOR)
    st = tr.sobretaxa(pt, sL, [SETOR], None, tr.horas_setor(pt, tri))
    st["imgr_a_de_b_musd"] = np.nan
    ap = aps.calcular(st, s, pe.reset_index(), g, ANO_SETOR).set_index(["pais_a", "pais_b"])
    gap = st.set_index(["pais_a", "pais_b"])["gap"]
    # blocos em separado: o do trabalho existe mesmo quando falta o EMTR do exportador
    bs = aps.base_setor(s, g, ANO_SETOR).xs(SETOR, level="setor")
    renda = pe["renda_trabalho_pib"] / 100
    k, e = pt.set_index("codigo"), pe
    # multiplicador do trabalho (autor, 21/12/2026): w = (salários − contribuições e impostos sobre a folha) ÷ valor da produção; M = 1 + w
    sg = s[(s.ano == ANO_SETOR) & s.setor.isin(GRUPOS_7_1[SETOR][1])].groupby("codigo")[["labr", "prod", "valu"]].sum(min_count=1)
    # fórmula v2 (Mapa de Isonomia, 21/12/2026): B1 carga = (1 + T_país) ÷ (1 + T_exp) − 1, T = impostos sobre a produção e os produtos
    # ÷ valor da produção (data/ivat/raw/carga_setor_G2.csv); S = s_país ÷ s_exp, s = parte do trabalho no valor adicionado (OCDE, 2022)
    T = pd.read_csv(RAW / "carga_setor_G2.csv").set_index("codigo")["carga_T"]
    s_va = (sg["labr"] / sg["valu"]).where(lambda v: v.between(0, 1, inclusive="right"))
    w_bruto = sg["labr"] / sg["prod"]
    w_liq = sg["labr"] * (1 - pe["tau_efetivo"].reindex(sg.index)) / sg["prod"]
    M = 1 + w_liq
    vazio = pd.DataFrame(columns=["importador", "exportador", "grupo", "indicador", "ano", "tarifa_pct"])
    arq_tar = RAW / "tarifas_g2.csv"
    tar = pd.read_csv(arq_tar) if arq_tar.exists() and arq_tar.stat().st_size > 1 else vazio
    tar = tar[tar.indicador == "AHS-SMPL-AVRG"].set_index(["importador", "exportador", "grupo"])["tarifa_pct"]
    plan = {}
    for x, d in lista.groupby("pais", sort=False):
        linhas = [{"pais": x, "parte_importacoes": np.nan}] + [{"pais": r.parceiro, "parte_importacoes": r.parte} for r in d.itertuples()]
        df = pd.DataFrame(linhas)
        df["horas_semana"] = df.pais.map(k["horas"])
        df["encargos_sobre_salario"] = df.pais.map(k["deveres_sobre_salario"])
        df["falta_trabalho"] = [np.nan if p == x else gap.get((x, p), np.nan) for p in df.pais]
        df["emtr_maquinas_software"] = df.pais.map(e["automacao_emtr"])
        df["falta_automacao_pp"] = (e["automacao_emtr"].get(x, np.nan) - df["emtr_maquinas_software"]).where(df.pais != x)
        df["trabalho_direto"] = df.pais.map(bs["parte_trabalho"]) * df["falta_trabalho"]
        df["trabalho_cadeia"] = df.pais.map(renda) * df.pais.map(bs["L_setor"]) * df["falta_trabalho"]
        df["automacao"] = df.pais.map(bs["parte_capital"]) * df["falta_automacao_pp"] / 100
        chk = [(p, ap["trabalho_direto"].get((x, p)), ap["automacao"].get((x, p))) for p in df.pais if (x, p) in ap.index]
        assert all(abs(df.set_index("pais").trabalho_direto[p] - u) < 1e-6 and abs(df.set_index("pais").automacao[p] - v) < 1e-6 for p, u, v in chk), x
        df["carga_T"] = df.pais.map(T)
        df["bloco_carga"] = ((1 + T.get(x, np.nan)) / (1 + df["carga_T"]) - 1).where(df.pais != x)
        df["parte_trabalho_va"] = df.pais.map(s_va)
        df["fator_S"] = (s_va.get(x, np.nan) / df["parte_trabalho_va"]).where(df.pais != x)
        df["ivat_v2"] = (1 + df["bloco_carga"]) * (1 + df["trabalho_direto"] + df["automacao"]) * df["fator_S"] - 1
        df["ivat_v2_sem_carga"] = (1 + df["trabalho_direto"] + df["automacao"]) * df["fator_S"] - 1
        df["w_bruto"] = df.pais.map(w_bruto)
        df["w_liquido"] = df.pais.map(w_liq)
        df["multiplicador_M"] = df.pais.map(M)
        df["fator_F"] = (M.get(x, np.nan) / df["multiplicador_M"]).where(df.pais != x)
        for gr, nm in (("50-63_TextCloth", "texteis"), ("64-67_Footwear", "calcados"), ("41-43_HidesSkins", "couros")):
            df[f"tarifa_pais_sobre_exp_{nm}"] = [np.nan if p == x else tar.get((x, p, gr), np.nan) for p in df.pais]
            df[f"tarifa_exp_sobre_pais_{nm}"] = [np.nan if p == x else tar.get((p, x, gr), np.nan) for p in df.pais]
            df[f"simetria_{nm}_pp"] = df[f"tarifa_pais_sobre_exp_{nm}"] - df[f"tarifa_exp_sobre_pais_{nm}"]
        df["fontes_faltando"] = [", ".join(n for n, v in (("horas", r.horas_semana), ("encargos", r.encargos_sobre_salario), ("EMTR", r.emtr_maquinas_software),
                                                             ("carga (B1)", r.carga_T), ("parte do trabalho no VA (S)", r.parte_trabalho_va)) if pd.isna(v))
                                 for r in df.itertuples()]
        plan[x] = df
    return plan


NOMES_EXTRA = {"AUT": "Áustria", "BEL": "Bélgica", "BGD": "Bangladesh", "BGR": "Bulgária", "CHE": "Suíça", "COL": "Colômbia", "CZE": "Tchéquia",
               "ESP": "Espanha", "KHM": "Camboja", "MMR": "Mianmar", "NLD": "Países Baixos", "PAK": "Paquistão", "PER": "Peru", "PRT": "Portugal",
               "ROU": "Romênia", "TUN": "Tunísia", "TUR": "Turquia", "TWN": "Taiwan", "E_O": "Demais da Europa (agregado da OCDE)"}
COLUNAS = {"pais": "País", "parte_importacoes": "Parte nas importações do setor (2024)", "horas_semana": "Horas por semana",
           "encargos_sobre_salario": "Encargos sobre o salário", "falta_trabalho": "Falta diante do país (trabalho)",
           "emtr_maquinas_software": "Carga sobre máquinas e software (EMTR)", "falta_automacao_pp": "Falta de automação (p.p.)",
           "trabalho_direto": "B2 trabalho", "trabalho_cadeia": "B2 trabalho, leitura da cadeia (referência)", "automacao": "B3 automação",
           "carga_T": "Carga sobre a produção (T)", "bloco_carga": "B1 carga", "parte_trabalho_va": "Parte do trabalho no valor adicionado (s)",
           "fator_S": "S = s do país ÷ s do exportador", "ivat_v2": "IVAT = (1 + B1) × (1 + B2 + B3) × S − 1", "ivat_v2_sem_carga": "IVAT sem B1 = (1 + B2 + B3) × S − 1",
           "w_bruto": "Salários ÷ produção (bruto)", "w_liquido": "Salários líquidos ÷ produção (w)", "multiplicador_M": "Multiplicador M = 1 + w",
           "fator_F": "Fator F = M do país ÷ M do exportador",
           "tarifa_pais_sobre_exp_texteis": "Tarifa do país sobre o exportador: têxteis e vestuário (%)", "tarifa_exp_sobre_pais_texteis": "Tarifa do exportador sobre o país: têxteis e vestuário (%)",
           "simetria_texteis_pp": "Diferença têxteis (p.p.)",
           "tarifa_pais_sobre_exp_calcados": "Tarifa do país sobre o exportador: calçados (%)", "tarifa_exp_sobre_pais_calcados": "Tarifa do exportador sobre o país: calçados (%)",
           "simetria_calcados_pp": "Diferença calçados (p.p.)",
           "tarifa_pais_sobre_exp_couros": "Tarifa do país sobre o exportador: couros (%)", "tarifa_exp_sobre_pais_couros": "Tarifa do exportador sobre o país: couros (%)",
           "simetria_couros_pp": "Diferença couros (p.p.)", "fontes_faltando": "Sem dado"}
FORMATOS = {"parte_importacoes": "0.0%", "horas_semana": "0.0", "encargos_sobre_salario": "0%", "falta_trabalho": "0%", "emtr_maquinas_software": "0.0",
            "falta_automacao_pp": "0.0", "trabalho_direto": "0.0%", "trabalho_cadeia": "0.0%", "automacao": "0.0%", "carga_T": "0.0%", "bloco_carga": "0.0%", "parte_trabalho_va": "0.0%", "fator_S": "0.000",
            "ivat_v2": "0.0%", "ivat_v2_sem_carga": "0.0%",
            "w_bruto": "0.0%", "w_liquido": "0.0%", "multiplicador_M": "0.000", "fator_F": "0.000"}
NOTAS = [
    "IVAT · planilhas do setor G2 (têxteis, vestuário, couro e calçados; ISIC C13T15) · AINU.Systems",
    "Cada aba é a planilha de um país: as regras de produção do país (primeira linha) ao lado das dos países que exportam para ele no setor.",
    "Exportadores: os que, em ordem de valor, cobrem 90% das importações do país no setor (OCDE, TiVA 2026, ano 2024).",
    "Encargos sobre o salário: contribuições sociais e impostos sobre a folha ÷ renda do trabalho (OCDE e OIT), mais férias, aviso e indenização (Banco Mundial, EW20); sem 13º.",
    "Horas por semana: OIT (indústria), com a triangulação de horas do AINU onde houver. Falta diante do país = custo dos deveres por hora no país ÷ custo no exportador − 1, com sinal (regra única do autor, 21/12/2026): positiva, o país carrega mais; negativa, o exportador carrega mais.",
    "EMTR: taxa efetiva marginal média sobre máquinas e software (OCDE, Corporate Tax Statistics). Falta de automação = EMTR do país − EMTR do exportador, em pontos percentuais, com sinal.",
    "Fórmula v2 (Mapa de Isonomia, 21/12/2026), um resultado para cada competidor, com sinal: positivo, o país carrega mais do que o exportador; negativo, o país tem vantagem. B1 carga = (1 + T do país) ÷ (1 + T do exportador) − 1, T = impostos sobre a produção e sobre os produtos (parte nacional) ÷ valor da produção do setor (IBGE TRU 2021, NBS 2020, Eurostat 2021, OCDE 2021). B2 trabalho = falta × parte do trabalho no valor da produção do exportador. B3 automação = falta de EMTR ÷ 100 × parte do capital no valor da produção do exportador. S = parte do trabalho no valor adicionado do país ÷ do exportador (OCDE, 2022). IVAT = (1 + B1) × (1 + B2 + B3) × S − 1.",
    "B1 disponível para Brasil, China, Itália e EUA; sem B1 o IVAT fica sem dado e a coluna IVAT sem B1 mostra os demais blocos. A leitura da cadeia do B2 fica como referência.",
    "Sem dado: a fonte comparável não publica o valor para o país e não há fonte nacional oficial conferida (contribuições e folha: Índia, Paquistão e Camboja; EMTR: Bangladesh, Camboja, Mianmar, Paquistão, Taiwan e Marrocos). Nada é estimado.",
    "Fontes nacionais oficiais (contribuições sociais, % do PIB): Taiwan, Ministério das Finanças (2023, 5,9%); Mianmar, Anuário Estatístico 2024, Tabelas 7.15 e 8.01 (2023-2024, 0,075%).",
    "Multiplicador do trabalho (autor, 21/12/2026): w = (remuneração do trabalho − contribuições sociais e impostos sobre a folha) ÷ valor da produção do setor (OCDE, TiVA e TiM, 2022; contribuições pelo τ efetivo de cada país); M = 1 + w; F = M do país ÷ M do exportador: acima de 1, o exportador paga menos salário por valor produzido. Impostos e subsídios à produção ainda fora do denominador (fonte comparável em levantamento).",
    "Tarifas: Banco Mundial, WITS (UNCTAD TRAINS), tarifa efetivamente aplicada (preferencial onde houver), média simples das linhas, por grupo de produtos (têxteis e vestuário SH 50-63, calçados 64-67, couros 41-43), ano mais recente com dado até 2025, nos dois sentidos. Diferença = tarifa do país sobre o exportador − tarifa do exportador sobre o país.",
    "Os 30 países do AINU vêm da base do IVAT (scripts/ivat/); os demais, de scripts/ivat/coletar_fornecedores.py, com as mesmas fontes.",
]


def main() -> None:
    import sys
    sys.path.insert(0, str(RAIZ))
    from src.i18n import nome_pais
    plan = montar(); pasta = OUT / "planilhas"; pasta.mkdir(exist_ok=True)
    nome = lambda c: NOMES_EXTRA.get(c) or nome_pais(c, "pt")
    arq = pasta / f"IVAT_{SETOR}_6_paises.xlsx"
    with pd.ExcelWriter(arq, engine="openpyxl") as xl:
        pd.DataFrame({"Notas": NOTAS}).to_excel(xl, sheet_name="Notas", index=False)
        for x, df in plan.items():
            df.round(4).to_csv(pasta / f"ivat_{x}_{SETOR}.csv", index=False, lineterminator="\n")
            v = df.assign(pais=df.pais.map(nome)).rename(columns=COLUNAS)
            v.to_excel(xl, sheet_name=nome(x)[:31], index=False)
            ws = xl.sheets[nome(x)[:31]]
            from openpyxl.utils import get_column_letter
            for j, c in enumerate(df.columns, start=1):
                L = get_column_letter(j); ws.column_dimensions[L].width = 34 if j == 1 else 14
                fmt = FORMATOS.get(c, "0.0" if c.startswith(("tarifa", "simetria")) else None)
                if fmt:
                    for cel in ws[L][1:]: cel.number_format = fmt
            ws.freeze_panes = "B2"
            print(f"{x}: {len(df) - 1} exportadores · completos {(df.fontes_faltando.iloc[1:] == '').sum()}")
        xl.sheets["Notas"].column_dimensions["A"].width = 160
    print("arquivo:", arq)


if __name__ == "__main__":
    main()
