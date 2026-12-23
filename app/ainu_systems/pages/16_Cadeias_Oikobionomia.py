"""
ainu.systems — Cadeias estratégicas de Oikobionomia: nutrientes e energia distribuída (página restrita: só com login).
Base de estudo do IVAT setorial do Compêndio do autor (22/12/2026). Dados em data/ivat/cadeias/, montados por
scripts/ivat/registro_cadeias.py; o agente diário das cadeias (16h) acrescenta as coletas.
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(RAIZ))

from src.auth import exigir_login
from src.i18n import seletor_idioma
from src.i18n_simulacao import ts

st.set_page_config(page_title="ainu.systems — Cadeias de Oikobionomia", layout="wide")
lang = seletor_idioma()
exigir_login(lambda k: ts(k, lang))
PT = lang == "pt"
PASTA = RAIZ / "data" / "ivat" / "cadeias"
NOME = {"nutrientes": "Nutrientes" if PT else "Nutrients", "energia_distribuida": "Energia distribuída" if PT else "Distributed energy"}

st.title("Cadeias estratégicas de Oikobionomia" if PT else "Strategic Oikobionomy chains")
st.markdown(
    "Fertilizantes, bioinsumos e recuperação de nutrientes; equipamentos de energia limpa, geração distribuída e armazenamento. "
    "Brasil, Costa Rica, Japão, Coreia do Sul e Itália. Medida: VP/SI do setor de referência ÷ VP/SI do setor comparado; "
    "alíquota = max(0, 1 − índice) sobre as importações vindas de cada concorrente; dados ausentes = n/d."
    if PT else
    "Fertilizers, bio-inputs and nutrient recovery; clean-energy equipment, distributed generation and storage. "
    "Brazil, Costa Rica, Japan, South Korea and Italy. Measure: VP/SI of the reference sector ÷ VP/SI of the compared sector; "
    "rate = max(0, 1 − index) on imports from each competitor; missing data = n/a.")

r = pd.read_csv(PASTA / "registro_cadeias.csv")
v = r[r.papel.isin(["referência", "comparado"])].copy()
v["setor"] = v.setor.map(NOME)
st.subheader("1. VP/SI por país e setor" if PT else "1. VP/SI by country and sector")
tab = v.pivot_table(index=["papel", "pais"], columns="setor", values="VP_SI", aggfunc="first")
anos = v.pivot_table(index=["papel", "pais"], columns="setor", values="ano", aggfunc="first")
fmt = tab.map(lambda x: "n/d" if pd.isna(x) else f"{x:.2f}".replace(".", "," if PT else "."))
# asterisco: VP/SI de setor mais largo que o da cadeia (nota iniciada por "*" em nacionais_cadeias.csv)
largo = v[v.nota.fillna("").str.startswith("*")]
for x in largo.itertuples():
    fmt.loc[(x.papel, x.pais), x.setor] += "*"
fa = anos.map(lambda x: "n/d" if pd.isna(x) else str(int(x))).add_suffix(" (ano)" if PT else " (year)")
st.dataframe(fmt.join(fa), width="stretch")
st.caption("Fonte: UNIDO INDSTAT 2026 (ISIC 2012; 2610+2710+2720) e fontes nacionais quando houver. Cada linha do CSV traz fonte e nota."
           if PT else "Source: UNIDO INDSTAT 2026 (ISIC 2012; 2610+2710+2720) and national sources where available.")

if len(largo):
    st.caption("\\* " + ("Costa Rica: BCCR, matriz insumo-produto 2022, em setores mais largos que os da cadeia. Nutrientes: substâncias químicas, "
               "pinturas e fibras artificiais (inclui adubos). Energia distribuída: equipamentos eletrônicos e painéis solares, baterias e cabos, "
               "motores e outro equipamento elétrico. A paridade da Costa Rica usa estes valores. Serão substituídos quando houver dado do setor específico."
               if PT else
               "Costa Rica: BCCR, 2022 input-output table, in sectors broader than those of the chain. Nutrients: chemicals, paints and man-made fibres "
               "(includes fertilizers). Distributed energy: electronic equipment and solar panels, batteries and cables, motors and other electrical "
               "equipment. Costa Rica's parity uses these values. They will be replaced when data for the specific sector are available."))

par = pd.read_csv(PASTA / "paridade_cadeias.csv")
st.subheader("2. Paridade por concorrente" if PT else "2. Parity by competitor")
if len(par):
    st.dataframe(par, width="stretch")
else:
    st.info("n/d: importações por origem em coleta pelo agente diário das cadeias." if PT else "n/a: imports by origin being collected by the daily chains agent.")

st.subheader("3. Polos: escala mínima e balanço de massa" if PT else "3. Hubs: minimum scale and mass balance")
st.dataframe(pd.read_csv(PASTA / "polos_cadeias.csv"), width="stretch")
st.subheader("4. Fontes da coleta" if PT else "4. Collection sources")
st.dataframe(pd.read_csv(PASTA / "fontes_cadeias.csv"), width="stretch")
c1, c2 = st.columns(2)
c1.download_button("Registro (CSV)" if PT else "Register (CSV)", (PASTA / "registro_cadeias.csv").read_bytes(), file_name="registro_cadeias.csv", mime="text/csv")
c2.download_button("Polos (CSV)" if PT else "Hubs (CSV)", (PASTA / "polos_cadeias.csv").read_bytes(), file_name="polos_cadeias.csv", mime="text/csv")
