"""
ainu.systems — Qualidade de vida por tipo de família.

Página só para usuários logados. Renda, pobreza, aperto no fim do mês e espaço em casa por tipo de domicílio (Itália), vida difícil e
dinheiro público por domicílio (Japão) e comparação por idade (OCDE: Itália, Japão, Coreia do Sul e Costa Rica).
Dados em src/qualidade_vida.py (test_qualidade_vida.py); fontes e limites em docs/qualidade_vida_fonte.md. Leitura complementar.
"""

import sys
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))

from src import qualidade_vida as Q
from src.auth import exigir_login
from src.i18n import nome_pais, seletor_idioma
from src.i18n_simulacao import ts

AZUL, LARANJA, CINZA = "#2a78d6", "#eb6834", "#a9b0ba"
IDADES = ("#7fb2ee", "#3a80d4", "#14508f")                 # menores de 18, 18 a 64, 65 ou mais (rampa ordinal)
INDICADORES = ("renda", "pobreza", "superlotacao", "aperto", "privacao")

TEXTOS = {
    "pt": {
        "titulo": "Qualidade de vida por tipo de família",
        "intro": "Como vivem as **famílias com crianças**, os **adultos sem filhos** e os **idosos**: renda, pobreza, aperto no fim do mês e espaço em casa.",
        "aviso": ("Leitura complementar: não integra o working paper. Cada fonte tem o seu ano e a sua definição; os valores da Itália, do Japão "
                  "e da OCDE **não se somam nem se comparam entre si**."),
        "nd": "n/d",
        "h1": "1. Itália, {ano}: por tipo de domicílio",
        "lead1": ("**O casal com três filhos ou mais tem renda ajustada ao número de moradores {queda}% menor que o casal sem filhos, e {sup_com}% vivem em casa "
                  "superlotada, contra {sup_sem}%.**"),
        "lead1b": ("Quem vive só com 65 anos ou mais também tem risco de pobreza alto ({pob}%) e dificuldade para fechar o mês ({ap}%); "
                   "a superlotação quase não aparece ({sup}%)."),
        "ind": "Indicador",
        "nomes_ind": {"renda": "Renda", "pobreza": "Risco de pobreza", "superlotacao": "Superlotação", "aperto": "Dificuldade para fechar o mês",
                      "privacao": "Privação severa"},
        "titulos_ind": {"renda": "Renda mediana equivalente, EUR por ano", "pobreza": "Abaixo de 60% da renda mediana, %",
                        "superlotacao": "Vivem em casa superlotada, %", "aperto": "Fecham o mês com alguma ou muita dificuldade, %",
                        "privacao": "Privação material e social severa, %"},
        "destaque": "Em azul, os domicílios com filhos; em cinza, os demais. Sem barra: a fonte não publica o valor.",
        "grupo": {"sem": "Sem filhos", "com": "Com filhos", "idosos": "Com idosos", "totais": "Totais"},
        "tipo": {"A1_LT65": "1 adulto com menos de 65, sem filhos", "A2_2LT65": "2 adultos com menos de 65, sem filhos",
                 "A2_DCH1": "2 adultos, 1 filho", "A2_DCH2": "2 adultos, 2 filhos", "A2_DCH_GE3": "2 adultos, 3 filhos ou mais",
                 "A1_DCH": "1 adulto com filhos", "A1_GE65": "1 adulto com 65 ou mais", "A2_GE1_GE65": "2 adultos, ao menos um com 65 ou mais",
                 "DCH": "Todos com filhos dependentes", "NDCH": "Todos sem filhos dependentes", "TOTAL": "Todos os domicílios"},
        "col": {"tipo": "Tipo de domicílio", "renda": "Renda (EUR)", "dif": "Renda x casal sem filhos", "pobreza": "Pobreza",
                "superlotacao": "Superlotação", "aperto": "Dificuldade", "privacao": "Privação"},
        "h2": "2. Japão, {ano}: o dinheiro de cada domicílio",
        "lead2": ("**O domicílio de idosos recebe em dinheiro público {razao} vezes o que recebe o domicílio com crianças "
                  "({pub_i} contra {pub_c} por ano). A renda por pessoa é quase igual ({pp_i} e {pp_c}), e mais domicílios com crianças "
                  "declaram vida difícil ({dif_c}% contra {dif_i}%).**"),
        "grupos_jp": {"todos": "Todos", "idosos": "De idosos", "nao_idosos": "Demais", "criancas": "Com crianças"},
        "linha_jp": "Por domicílio e por ano (¥ 10 mil)",
        "linhas_jp": [("vida_dificil", "**Declaram vida difícil (%)**"), ("pessoas", "Pessoas por domicílio"), ("renda", "**Renda média**"),
                      ("disponivel", "Renda disponível média"), ("por_pessoa", "**Renda média por pessoa**"), ("trabalho", "Do trabalho"),
                      ("pensoes", "Pensões públicas"), ("beneficios", "Outros benefícios sociais"), ("auxilio_crianca", "dos quais auxílio-criança"),
                      ("patrimonio", "Patrimônio"), ("outros", "Outros"), ("publico", "**Dinheiro público (pensões + benefícios)**"),
                      ("parte_publica", "Parte do dinheiro público na renda (%)")],
        "nota_jp": ("Renda de {renda_ano}; vida difícil e pessoas por domicílio de {ano}. *De idosos*: só pessoas de 65 anos ou mais, com ou sem menores de 18 solteiros. "
                    "*Com crianças*: ao menos uma pessoa menor de 18. Não inclui serviços (saúde, escola)."),
        "h3": "3. Por idade, nos quatro países (OCDE)",
        "lead3": "**No quinto mais pobre, as crianças são as que mais vivem em casa superlotada na Itália, na Coreia do Sul e na Costa Rica, e os idosos são os que menos vivem nessa condição.**",
        "sup_titulo": "Superlotação no quinto mais pobre da população, %",
        "idade": ("Menores de 18", "18 a 64", "65 ou mais"),
        "sup_nota": "Japão: não está neste gráfico da OCDE.",
        "pob_titulo": "Pobreza relativa (abaixo de 50% da renda mediana), %",
        "pob": ("Crianças (0 a 17)", "População total"),
        "lead4": ("**A criança é mais pobre que a população total na Itália e na Costa Rica; no Japão e na Coreia do Sul, é menos pobre.**"),
        "ocde": "Média OCDE",
        "pais": "País", "ano": "Anos (superlotação / pobreza)", "sup_col": "Superlotação",
        "medida": "Valores medidos na posição dos marcadores nos gráficos da OCDE; erro aproximado de 0,3 ponto.",
        "exp": "Método e limites",
        "metodo": ("- **Renda equivalente:** renda disponível do domicílio ajustada pelo tamanho e pela idade dos moradores; permite comparar tipos de domicílio.\n"
                   "- **Superlotação:** definição europeia de número mínimo de cômodos conforme quem mora na casa. A OCDE avisa que os países de fora da Europa não são plenamente comparáveis.\n"
                   "- **Dificuldade para fechar o mês:** soma das respostas *muita dificuldade*, *dificuldade* e *alguma dificuldade*.\n"
                   "- A superlotação é tratada pela OMS como risco à saúde ([diretrizes de moradia e saúde, 2018](https://www.who.int/news/item/26-11-2018-housing-impacts-health-new-who-guidelines-on-housing-and-health)).\n"
                   "- Os indicadores descrevem situações; não isolam o efeito de ter filhos de outras diferenças entre os domicílios."),
        "fontes": "Fontes: ",
    },
    "en": {
        "titulo": "Quality of life by type of family",
        "intro": "How **families with children**, **adults without children** and **older people** live: income, poverty, making ends meet and space at home.",
        "aviso": ("Complementary reading: not part of the working paper. Each source has its own year and definitions; figures for Italy, Japan "
                  "and the OECD **are not to be added or compared with one another**."),
        "nd": "n/a",
        "h1": "1. Italy, {ano}: by household type",
        "lead1": ("**A couple with three or more children has an equivalised income {queda}% lower than a childless couple, and {sup_com}% live in an "
                  "overcrowded home, against {sup_sem}%.**"),
        "lead1b": ("People aged 65 or over who live alone also face a high risk of poverty ({pob}%) and difficulty making ends meet ({ap}%); "
                   "overcrowding hardly appears ({sup}%)."),
        "ind": "Indicator",
        "nomes_ind": {"renda": "Income", "pobreza": "Risk of poverty", "superlotacao": "Overcrowding", "aperto": "Making ends meet",
                      "privacao": "Severe deprivation"},
        "titulos_ind": {"renda": "Median equivalised income, EUR per year", "pobreza": "Below 60% of median income, %",
                        "superlotacao": "Living in an overcrowded home, %", "aperto": "Making ends meet with some or great difficulty, %",
                        "privacao": "Severe material and social deprivation, %"},
        "destaque": "In blue, households with children; in grey, the others. No bar: the source does not publish the figure.",
        "grupo": {"sem": "Without children", "com": "With children", "idosos": "With older people", "totais": "Totals"},
        "tipo": {"A1_LT65": "1 adult under 65, no children", "A2_2LT65": "2 adults under 65, no children",
                 "A2_DCH1": "2 adults, 1 child", "A2_DCH2": "2 adults, 2 children", "A2_DCH_GE3": "2 adults, 3 or more children",
                 "A1_DCH": "1 adult with children", "A1_GE65": "1 adult aged 65 or over", "A2_GE1_GE65": "2 adults, at least one 65 or over",
                 "DCH": "All with dependent children", "NDCH": "All without dependent children", "TOTAL": "All households"},
        "col": {"tipo": "Household type", "renda": "Income (EUR)", "dif": "Income vs childless couple", "pobreza": "Poverty",
                "superlotacao": "Overcrowding", "aperto": "Difficulty", "privacao": "Deprivation"},
        "h2": "2. Japan, {ano}: each household's money",
        "lead2": ("**A household of older people receives {razao} times as much public money as a household with children "
                  "({pub_i} against {pub_c} a year). Income per person is almost the same ({pp_i} and {pp_c}), and more households with children "
                  "say life is hard ({dif_c}% against {dif_i}%).**"),
        "grupos_jp": {"todos": "All", "idosos": "Older people", "nao_idosos": "Others", "criancas": "With children"},
        "linha_jp": "Per household per year (¥10 thousand)",
        "linhas_jp": [("vida_dificil", "**Say life is hard (%)**"), ("pessoas", "People per household"), ("renda", "**Average income**"),
                      ("disponivel", "Average disposable income"), ("por_pessoa", "**Average income per person**"), ("trabalho", "From work"),
                      ("pensoes", "Public pensions"), ("beneficios", "Other social benefits"), ("auxilio_crianca", "of which child allowance"),
                      ("patrimonio", "Property"), ("outros", "Other"), ("publico", "**Public money (pensions + benefits)**"),
                      ("parte_publica", "Public money as share of income (%)")],
        "nota_jp": ("Income for {renda_ano}; hardship and people per household for {ano}. *Older people*: only people aged 65 or over, with or without unmarried under-18s. "
                    "*With children*: at least one person under 18. Services (health, school) are not included."),
        "h3": "3. By age, in the four countries (OECD)",
        "lead3": "**In the poorest fifth, children are the most likely to live in an overcrowded home in Italy, South Korea and Costa Rica; older people the least.**",
        "sup_titulo": "Overcrowding in the poorest fifth of the population, %",
        "idade": ("Under 18", "18 to 64", "65 or over"),
        "sup_nota": "Japan: not in this OECD chart.",
        "pob_titulo": "Relative poverty (below 50% of median income), %",
        "pob": ("Children (0 to 17)", "Total population"),
        "lead4": ("**Children are poorer than the population as a whole in Italy and Costa Rica; in Japan and South Korea they are less poor.**"),
        "ocde": "OECD average",
        "pais": "Country", "ano": "Years (overcrowding / poverty)", "sup_col": "Overcrowding",
        "medida": "Values measured from the position of the markers in the OECD charts; error of about 0.3 points.",
        "exp": "Method and limits",
        "metodo": ("- **Equivalised income:** household disposable income adjusted for the size and age of its members; it allows household types to be compared.\n"
                   "- **Overcrowding:** the European definition of a minimum number of rooms given who lives in the home. The OECD warns that non-European countries are not fully comparable.\n"
                   "- **Making ends meet:** sum of the answers *great difficulty*, *difficulty* and *some difficulty*.\n"
                   "- The WHO treats overcrowding as a health risk ([housing and health guidelines, 2018](https://www.who.int/news/item/26-11-2018-housing-impacts-health-new-who-guidelines-on-housing-and-health)).\n"
                   "- The indicators describe situations; they do not isolate the effect of having children from other differences between households."),
        "fontes": "Sources: ",
    },
}

st.set_page_config(page_title="ainu.systems — Qualidade de vida", layout="wide")
lang = seletor_idioma()
exigir_login(lambda k: ts(k, lang))
PT = lang == "pt"
L = TEXTOS["pt" if PT else "en"]


def num(v, casas: int = 1) -> str:
    if v is None:
        return L["nd"]
    s = f"{v:,.{casas}f}"
    return s.translate(str.maketrans(",.", ".,")) if PT else s


def ienes(man: float) -> str:
    """Valor em 万円 (dezenas de milhares) -> texto em milhões ou milhares de ienes."""
    v = man * 1e4
    if v >= 1e6:
        t = f"{num(v / 1e6, 2)} {'milhões' if PT else 'million'}"
    else:
        t = f"{num(v / 1e3, 0)} {'mil' if PT else 'thousand'}"
    return f"¥ {t}" if PT else f"¥{t}"


def tabela(cabecalho, linhas) -> str:
    sep = "|:--|" + "--:|" * (len(cabecalho) - 1)
    return "\n".join(["| " + " | ".join(cabecalho) + " |", sep] + ["| " + " | ".join(l) + " |" for l in linhas])


def pais(iso: str) -> str:
    return L["ocde"] if iso == "OCDE" else nome_pais(iso, lang)


def layout(fig, altura: int, **extra):
    fig.update_layout(height=altura, margin=dict(l=10, r=10, t=10, b=10), separators=",." if PT else ".,", **extra)
    return fig


st.markdown("<style>[data-testid='stMarkdownContainer'] table{display:block;max-width:100%;overflow-x:auto}</style>",
            unsafe_allow_html=True)                       # em telas estreitas a tabela rola sozinha, sem alargar a página
st.title(L["titulo"])
st.markdown(L["intro"])
st.info(L["aviso"])

# ---------------------------------------------------------------- 1. Itália
st.subheader(L["h1"].format(ano=Q.ITALIA_ANO))
tres, casal, so = Q.italia("A2_DCH_GE3"), Q.italia(Q.REFERENCIA_ITALIA), Q.italia("A1_GE65")
st.markdown(L["lead1"].format(queda=num(-tres["renda_vs_referencia"], 0), sup_com=num(tres["superlotacao"]), sup_sem=num(casal["superlotacao"])))
st.markdown(L["lead1b"].format(pob=num(so["pobreza"]), ap=num(so["aperto"]), sup=num(so["superlotacao"])))
indicador = st.radio(L["ind"], INDICADORES, format_func=lambda k: L["nomes_ind"][k], horizontal=True, index=2)
ordem = [c for g in ("sem", "com", "idosos", "totais") for c in Q.GRUPOS_ITALIA[g]]
valores = [Q.italia(c)[indicador] for c in ordem]
casas = 0 if indicador == "renda" else 1
fig = go.Figure(go.Bar(
    y=[L["tipo"][c] for c in ordem], x=[v or 0 for v in valores], orientation="h",
    marker=dict(color=[AZUL if c in Q.GRUPOS_ITALIA["com"] or c == "DCH" else CINZA for c in ordem], cornerradius=4),
    text=[num(v, casas) for v in valores], textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{text}<extra></extra>",
))
st.markdown(f"**{L['titulos_ind'][indicador]}**")
layout(fig, 430, showlegend=False, yaxis=dict(autorange="reversed", automargin=True),
       xaxis=dict(visible=False, range=[0, max(v for v in valores if v is not None) * 1.2]))
st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key="italia")
st.caption(L["destaque"])


def linha_italia(c: str) -> list:
    d = Q.italia(c)
    dif = d["renda_vs_referencia"]
    texto_dif = L["nd"] if dif is None else ("—" if c == Q.REFERENCIA_ITALIA else ("+" if dif > 0 else "−") + num(abs(dif), 0) + "%")
    return [L["tipo"][c], num(d["renda"], 0), texto_dif] + [num(d[k]) + ("%" if d[k] is not None else "") for k in INDICADORES[1:]]


st.markdown(tabela([L["col"][k] for k in ("tipo", "renda", "dif", "pobreza", "superlotacao", "aperto", "privacao")], [linha_italia(c) for c in ordem]))

# ---------------------------------------------------------------- 2. Japão
st.subheader(L["h2"].format(ano=Q.JAPAO_ANO))
idosos, criancas = Q.japao("idosos"), Q.japao("criancas")
st.markdown(L["lead2"].format(razao=num(Q.razao_dinheiro_publico()), pub_i=ienes(idosos["publico"]), pub_c=ienes(criancas["publico"]),
                              pp_i=ienes(idosos["por_pessoa"]), pp_c=ienes(criancas["por_pessoa"]),
                              dif_c=num(criancas["vida_dificil"]), dif_i=num(idosos["vida_dificil"])))
jp = {g: Q.japao(g) for g in Q.GRUPOS_JAPAO}
st.markdown(tabela([L["linha_jp"]] + [L["grupos_jp"][g] for g in Q.GRUPOS_JAPAO],
                   [[rotulo] + [num(jp[g][k], 2 if k == "pessoas" else 1) for g in Q.GRUPOS_JAPAO] for k, rotulo in L["linhas_jp"]]))
st.caption(L["nota_jp"].format(renda_ano=Q.JAPAO_ANO_RENDA, ano=Q.JAPAO_ANO))

# ---------------------------------------------------------------- 3. OCDE
st.subheader(L["h3"])
st.markdown(L["lead3"])
com_sup = [i for i in ("ITA", "KOR", "CRI", "OCDE") if Q.SUPERLOTACAO[i]]
fig = go.Figure([
    go.Bar(name=nome, x=[pais(i) for i in com_sup], y=[Q.SUPERLOTACAO[i][n + 1] for i in com_sup], marker=dict(color=IDADES[n], cornerradius=4),
           text=[num(Q.SUPERLOTACAO[i][n + 1], 0) for i in com_sup], textposition="outside", cliponaxis=False,
           hovertemplate="%{x}, " + nome + ": %{text}%<extra></extra>")
    for n, nome in enumerate(L["idade"])])
st.markdown(f"**{L['sup_titulo']}**")
layout(fig, 330, barmode="group", bargap=0.25, bargroupgap=0.08, legend=dict(orientation="h", y=1.12, x=0),
       yaxis=dict(visible=False, range=[0, 54]))
st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key="superlotacao")
st.caption(L["sup_nota"])

st.markdown(L["lead4"])
paises = list(Q.PAISES) + ["OCDE"]
fig = go.Figure([
    go.Bar(name=nome, x=[pais(i) for i in paises], y=[Q.POBREZA[i][n + 1] for i in paises], marker=dict(color=(AZUL, LARANJA)[n], cornerradius=4),
           text=[num(Q.POBREZA[i][n + 1]) for i in paises], textposition="outside", cliponaxis=False,
           hovertemplate="%{x}, " + nome + ": %{text}%<extra></extra>")
    for n, nome in enumerate(L["pob"])])
st.markdown(f"**{L['pob_titulo']}**")
layout(fig, 330, barmode="group", bargap=0.25, bargroupgap=0.08, legend=dict(orientation="h", y=1.12, x=0),
       yaxis=dict(visible=False, range=[0, 36]))
st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key="pobreza")


def linha_ocde(iso: str) -> list:
    s, p = Q.SUPERLOTACAO[iso], Q.POBREZA[iso]
    sup = [num(v, 0) for v in s[1:]] if s else [L["nd"]] * 3
    anos = f"{s[0] if s and s[0] else '—'} / {p[0] or '—'}"
    return [pais(iso), *sup, num(p[1]), num(p[2]), anos]


pobreza_col = ("Pobreza, crianças", "Pobreza, total") if PT else ("Poverty, children", "Poverty, total")
st.markdown(tabela([L["pais"], *[f"{L['sup_col']}, {i.lower()}" for i in L["idade"]], *pobreza_col, L["ano"]],
                   [linha_ocde(i) for i in paises]))
st.caption(L["medida"])

with st.expander(L["exp"]):
    st.markdown(L["metodo"])
st.caption(L["fontes"] + " · ".join(f"[{pt if PT else en}]({url})" for pt, en, url in Q.FONTES.values()))
