"""
ainu.systems — Contas por coorte e por casal.

Página só para usuários logados. O que cada posição do ciclo recebe, entrega e conserva; o investimento do casal com a fecundidade de cada país;
o valor de simetria; quem põe nas crianças; e as razões do Narayama Invertido. Itália, Coreia do Sul, Japão e Costa Rica.
Cálculo em src/contas_coorte.py (test_contas_coorte.py); fontes e limites em docs/contas_coorte_fonte.md. Leitura complementar.
"""

import sys
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))

from src import contas_coorte as C
from src.auth import exigir_login
from src.i18n import nome_pais, seletor_idioma
from src.i18n_simulacao import ts

AZUL, VERMELHO = "#2a78d6", "#e34948"
SIMBOLO = {"ITA": "€", "KOR": "₩", "JPN": "¥", "CRI": "₡"}
CASAS = {"ITA": 1, "KOR": 1, "JPN": 2, "CRI": 2}          # nas tabelas e gráficos por pessoa

TEXTOS = {
    "pt": {
        "titulo": "Contas por coorte e por casal",
        "intro": ("O que cada posição do ciclo de vida **recebe, entrega e conserva**, quanto o casal investe na geração seguinte e quanto a sociedade, "
                  "por meio do Estado, deve restituir-lhe. Itália (2023), Coreia do Sul (2024), Japão (2019) e Costa Rica (2013)."),
        "aviso": ("Leitura complementar: não integra o working paper. A divisão dos adultos entre **com e sem filhos é simulada**; no Japão e na Costa Rica "
                  "o cuidado sem remuneração é só o dos filhos; a Coreia do Sul publica as transferências em saldo. Cada país está na sua moeda e no seu ano."),
        "cortes": "Descendentes: 0 a 22 anos (Japão, 0 a 24). Estruturadores: 23 a 60 (Japão, 25 a 62), com e sem filhos. Ascendentes: 61 ou mais (Japão, 63 ou mais).",
        "pos": {"D": "Descendentes", "U": "URSS com filhos", "S": "Adultos sem filhos", "A": "Ascendentes"},
        "pos_curto": {"D": "Descen-<br>dentes", "U": "URSS com<br>filhos", "S": "Adultos<br>sem filhos", "A": "Ascen-<br>dentes"},
        "unid": {"ITA": "mil €", "KOR": "milhões de ₩", "JPN": "milhões de ¥", "CRI": "milhões de ₡"},
        "nd": "n/d", "no_saldo": "no saldo", "sem_idosos": "sem o cuidado a idosos, não medido",
        "h1": "1. Quem recebe e quem entrega, por pessoa e por ano",
        "modo": "Conta", "modos": ["Saldo total, com família e cuidado", "Saldo só com o Estado"],
        "leg": {0: ("recebe mais do que entrega", "entrega mais do que recebe"), 1: ("recebe do Estado mais do que paga", "paga ao Estado mais do que recebe")},
        "leitura": {0: "**Os adultos com filhos têm o maior saldo negativo de todas as posições nos quatro países.**",
                    1: ("**Só com o Estado, o Ascendente fica à frente do Descendente na Itália, no Japão e na Costa Rica.** Na Coreia do Sul, o saldo público "
                        "favorece o Descendente. Aqui, adultos com e sem filhos diferem apenas pela transferência pública à família: assim é por construção.")},
        "cada_escala": "Cada país tem a sua escala.",
        "h2": "2. O Narayama Invertido: o futuro sacrificado em nome do presente",
        "razao": "Razão por pessoa",
        "r": {"estado_recebido_a_d": "Estado, recebido em dinheiro e serviços: Ascendente ÷ Descendente",
              "estado_saldo_a_d": "Estado, saldo (recebido − tributos): Ascendente ÷ Descendente",
              "recebido_total_a_d": "Tudo o que é recebido, com a família: Ascendente ÷ Descendente",
              "saldo_negativo_u_s": "Saldo negativo total: URSS com filhos ÷ adultos sem filhos"},
        "h2_nota": ("Na Itália, no Japão e na Costa Rica, o Estado entrega ao Ascendente um múltiplo do que entrega à criança; a família, sobretudo os pais, cobre a diferença. "
                    "Quem fecha a conta da criança são os pais; quem fecha a do idoso é o Estado."),
        "h3": "3. A conta completa de cada posição",
        "pais": "País", "conta": "Por pessoa e por ano",
        "linhas": {"yl": "Renda própria do trabalho", "din": "Estado: dinheiro", "serv": "Estado: serviços", "fam_rec": "Família: dinheiro",
                   "sp_rec": "Cuidado não remunerado recebido", "recebe": "**Total recebido**", "imp": "Tributos pagos", "fam_da": "Dinheiro dado à família",
                   "sp_da": "Cuidado não remunerado dado", "entrega": "**Total entregue**", "estado": "Saldo só com o Estado",
                   "saldo": "**Saldo total (recebido − entregue)**", "conserva": "**Conserva (renda própria + saldo)**"},
        "kor_nota": ("Coreia do Sul: em *Estado: dinheiro* aparecem só pensões e proteção social dos Ascendentes; o restante entra no saldo com o Estado. "
                     "O total recebido não inclui esse restante."),
        "h4": "4. O casal com a fecundidade de hoje",
        "h4_intro": "Dois adultos médios em idade de estruturação, com a taxa de fecundidade total de 2025 de cada país. Valores por casal e por ano.",
        "comp": "Por casal e por ano",
        "c": {"tft": "Taxa de fecundidade total (2025)", "renda": "Renda anual do casal", "din": "Dinheiro dos pais aos filhos",
              "horas": "Horas sem remuneração com os filhos", "idosos": "Cuidado de idosos e dependentes", "base": "**Base restituível B**",
              "pct": "**B em % da renda do casal**", "n": "Entre os casais com filhos: filhos por casal", "com": "Entre os casais com filhos: dinheiro e horas com os filhos, % da renda"},
        "zero_saldo": "0 em saldo",
        "g_titulo": "As mesmas horas, a dois preços",
        "g_intro": ("O custo de contratar o cuidado é o mínimo. A segunda conta usa o salário-hora de quem faz o trabalho, mulher e homem, "
                    "nunca abaixo daquele mínimo. O dinheiro dos pais aos filhos é o mesmo nas duas."),
        "g_simulacao": "simulação",
        "g": {"horas": "Horas sem remuneração por ano, no casal", "parte": "Parte da mulher nas horas", "w_c": "Hora pela contratação",
              "w_p": "Hora própria, mulher / homem", "v_c": "Valor das horas, pela contratação", "v_p": "Valor das horas, pelo salário próprio",
              "p_c": "B em % da renda, pela contratação", "p_p": "B em % da renda, pelo salário próprio",
              "s_c": "**Simetria por mês, pela contratação**", "s_p": "**Simetria por mês, pelo salário próprio**"},
        "filhos_idosos": "{a}% (filhos); {b}% (idosos)",
        "g_notas": ("**Horas:** Itália, observadas (ISTAT, 2014), filhos e idosos. Coreia do Sul, derivadas: o saldo das contas de tempo em won dividido por ₩ 12.180; inclui trabalho doméstico. "
                    "Japão (conta oficial de 2021) e Costa Rica (pesquisa de uso do tempo de 2022), só filhos, levadas ao ano do perfil pelo número de crianças.\n\n"
                    "**Hora pela contratação:** Itália, mínimo contratual da babá (2026); Coreia do Sul, tarifa do serviço público de cuidado infantil (2025); Japão, salário de educadora infantil da conta oficial, nos preços de 2019; "
                    "Costa Rica, valor por hora da conta do Banco Central, nos preços de 2013. **Hora própria:** Itália, ISTAT 2022; Coreia do Sul, junho de 2024; Japão, ganho mensal regular de 2025 por 165 horas; "
                    "Costa Rica, renda anual do trabalho do adulto por 2.000 horas, igual para os dois.\n\n"
                    "**Parte da mulher:** Itália, horas de 2014; Coreia do Sul, horas a mais com criança pequena (2024); Japão, cuidado de filhos (2021); Costa Rica, horas de cuidado de menores (2022)."),
        "g_frase": "**Na Itália, pelo salário-hora próprio, o valor de simetria do casal passa de {c} para {p} por mês.**",
        "h5": "5. O valor de simetria: o que se deve restituir ao casal",
        "formula": r"\text{Simetria}_{casal} = 0{,}75 \times \left[G_{filhos} + V(T_{filhos}) + V(T_{idosos\ dependentes})\right]",
        "s": {"ano": "**Restituição por ano (ρ = 0,75)**", "faixa": "Faixa (ρ de 0,65 a 0,85)", "mes": "**Por mês**", "tot": "Em 23 anos, sem desconto",
              "hoje": "Benefício em dinheiro hoje, por ano", "total_pais": "Total do país por ano (ρ = 0,75)"},
        "frase": "**Na Itália, o casal deve receber de volta cerca de {deve} por mês, durante 23 anos; em dinheiro, recebe hoje cerca de {hoje}.**",
        "a": "a", "milhao": "milhão", "milhoes": "milhões", "mil": "mil", "bilhoes": "bilhões", "trilhoes": "trilhões",
        "h6": "6. Quem põe nas crianças e nos jovens",
        "h6_intro": "De cada 100 postos nos Descendentes (dinheiro da família, tributos e, onde medido, cuidado), quanto vem de cada posição.",
        "exp": "Método, suposições e limites",
        "metodo": ("- **Recebe:** dinheiro e serviços do Estado, dinheiro da família e cuidado sem pagamento. **Entrega:** tributos, dinheiro à família e cuidado.\n"
                   "- **Simulado:** parcela dos adultos que teve filho (Itália 77%, Japão 72%, Coreia do Sul 87%, Costa Rica 86%), com a mesma renda, tributos e recebimentos por pessoa. "
                   "A transferência privada aos Descendentes e a transferência pública à família são atribuídas aos adultos com filhos.\n"
                   "- **Horas:** Itália, ISTAT (horas de 2014) a € 7,45 por hora; Coreia do Sul, saldo das contas de tempo de 2024. Japão, conta oficial de 2021 (¥ 14,418 trilhões), e Costa Rica, Banco Central, 2022 (₡ 1,28 trilhão, lido na imprensa), levadas ao ano do perfil pelo número de crianças e pelos preços; todo o cuidado é atribuído aos adultos com filhos.\n"
                   "- A renda de ativos não entra. Os anos diferem entre países. Não comparar níveis entre moedas.\n"
                   "- A taxa de fecundidade da Costa Rica (1,12) vem do INEC via imprensa; a ONU estima 1,31 para 2025."),
        "fontes": "Fontes: ",
    },
    "en": {
        "titulo": "Accounts by cohort and by couple",
        "intro": ("What each position in the life cycle **receives, gives and keeps**, how much the couple invests in the next generation and how much society, "
                  "through the State, owes back to it. Italy (2023), South Korea (2024), Japan (2019) and Costa Rica (2013)."),
        "aviso": ("Complementary reading: not part of the working paper. The split of adults into **with and without children is simulated**; in Japan and Costa Rica "
                  "unpaid care covers the children only; South Korea publishes transfers on a net basis. Each country is in its own currency and year."),
        "cortes": "Descendants: ages 0 to 22 (Japan, 0 to 24). Structurers: 23 to 60 (Japan, 25 to 62), with and without children. Ascendants: 61 and over (Japan, 63 and over).",
        "pos": {"D": "Descendants", "U": "URSS with children", "S": "Adults without children", "A": "Ascendants"},
        "pos_curto": {"D": "Descen-<br>dants", "U": "URSS with<br>children", "S": "Childless<br>adults", "A": "Ascen-<br>dants"},
        "unid": {"ITA": "€ thousand", "KOR": "₩ million", "JPN": "¥ million", "CRI": "₡ million"},
        "nd": "n/a", "no_saldo": "in net", "sem_idosos": "excluding care of older people, not measured",
        "h1": "1. Who receives and who gives, per person per year",
        "modo": "Account", "modos": ["Total balance, with family and care", "Balance with the State only"],
        "leg": {0: ("receives more than gives", "gives more than receives"), 1: ("receives more from the State than pays", "pays the State more than receives")},
        "leitura": {0: "**Adults with children have the largest negative balance of all positions in the four countries.**",
                    1: ("**With the State alone, Ascendants are ahead of Descendants in Italy, Japan and Costa Rica.** In South Korea the public balance "
                        "favours Descendants. Here, adults with and without children differ only by the public family transfer: that is by construction.")},
        "cada_escala": "Each country has its own scale.",
        "h2": "2. Inverted Narayama: the future sacrificed for the present",
        "razao": "Ratio per person",
        "r": {"estado_recebido_a_d": "State, received in cash and services: Ascendant ÷ Descendant",
              "estado_saldo_a_d": "State, balance (received − taxes): Ascendant ÷ Descendant",
              "recebido_total_a_d": "Everything received, family included: Ascendant ÷ Descendant",
              "saldo_negativo_u_s": "Total negative balance: URSS with children ÷ adults without children"},
        "h2_nota": ("In Italy, Japan and Costa Rica, the State hands the Ascendant a multiple of what it hands the child; the family, above all the parents, covers the difference. "
                    "The parents close the child's account; the State closes the older person's."),
        "h3": "3. The full account of each position",
        "pais": "Country", "conta": "Per person per year",
        "linhas": {"yl": "Own labour income", "din": "State: cash", "serv": "State: services", "fam_rec": "Family: money",
                   "sp_rec": "Unpaid care received", "recebe": "**Total received**", "imp": "Taxes paid", "fam_da": "Money given to family",
                   "sp_da": "Unpaid care given", "entrega": "**Total given**", "estado": "Balance with the State only",
                   "saldo": "**Total balance (received − given)**", "conserva": "**Keeps (own income + balance)**"},
        "kor_nota": ("South Korea: *State: cash* shows only the Ascendants' pensions and social protection; the rest enters the balance with the State. "
                     "Total received does not include that rest."),
        "h4": "4. The couple at today's fertility",
        "h4_intro": "Two average adults of structuring age, with each country's 2025 total fertility rate. Values per couple per year.",
        "comp": "Per couple per year",
        "c": {"tft": "Total fertility rate (2025)", "renda": "Couple's annual income", "din": "Parents' money to children",
              "horas": "Unpaid hours with the children", "idosos": "Care of older people and dependants", "base": "**Base to be restored, B**",
              "pct": "**B as % of the couple's income**", "n": "Among couples with children: children per couple", "com": "Among couples with children: money and hours for the children, % of income"},
        "zero_saldo": "0 in net",
        "g_titulo": "The same hours at two prices",
        "g_intro": ("The cost of hiring the care is the minimum. The second account uses the hourly pay of whoever does the work, woman and man, "
                    "never below that minimum. The parents' money to children is the same in both."),
        "g_simulacao": "simulation",
        "g": {"horas": "Unpaid hours per couple per year", "parte": "Woman's share of the hours", "w_c": "Hour at hiring cost",
              "w_p": "Own hour, woman / man", "v_c": "Value of the hours, at hiring cost", "v_p": "Value of the hours, at own pay",
              "p_c": "B as % of income, at hiring cost", "p_p": "B as % of income, at own pay",
              "s_c": "**Symmetry per month, at hiring cost**", "s_p": "**Symmetry per month, at own pay**"},
        "filhos_idosos": "{a}% (children); {b}% (elderly)",
        "g_notas": ("**Hours:** Italy, observed (ISTAT, 2014), children and older people. South Korea, derived: the net won balance of the time accounts divided by ₩12,180; it includes housework. "
                    "Japan (official account, 2021) and Costa Rica (time-use survey, 2022), children only, brought to the profile year by the number of children.\n\n"
                    "**Hour at hiring cost:** Italy, contract minimum for a babysitter (2026); South Korea, public childcare service fee (2025); Japan, nursery teachers' pay in the official account, at 2019 prices; "
                    "Costa Rica, value per hour in the Central Bank account, at 2013 prices. **Own hour:** Italy, ISTAT 2022; South Korea, June 2024; Japan, 2025 monthly scheduled earnings over 165 hours; "
                    "Costa Rica, adult annual labour income over 2,000 hours, the same for both.\n\n"
                    "**Woman's share:** Italy, 2014 hours; South Korea, extra hours with a young child (2024); Japan, childcare (2021); Costa Rica, hours of care of minors (2022)."),
        "g_frase": "**In Italy, at own hourly pay, the couple's symmetry value goes from {c} to {p} a month.**",
        "h5": "5. The symmetry value: what should be restored to the couple",
        "formula": r"\text{Symmetry}_{couple} = 0.75 \times \left[G_{children} + V(T_{children}) + V(T_{dependent\ elderly})\right]",
        "s": {"ano": "**Restitution per year (ρ = 0.75)**", "faixa": "Range (ρ from 0.65 to 0.85)", "mes": "**Per month**", "tot": "Over 23 years, undiscounted",
              "hoje": "Cash benefit today, per year", "total_pais": "Country total per year (ρ = 0.75)"},
        "frase": "**In Italy, the couple should get back about {deve} a month, for 23 years; in cash, it receives about {hoje} today.**",
        "a": "to", "milhao": "million", "milhoes": "million", "mil": "thousand", "bilhoes": "billion", "trilhoes": "trillion",
        "h6": "6. Who puts money and care into children and young people",
        "h6_intro": "Of every 100 put into Descendants (family money, taxes and, where measured, care), how much comes from each position.",
        "exp": "Method, assumptions and limits",
        "metodo": ("- **Receives:** State cash and services, family money and unpaid care. **Gives:** taxes, money to family and care.\n"
                   "- **Simulated:** share of adults who had a child (Italy 77%, Japan 72%, South Korea 87%, Costa Rica 86%), with the same income, taxes and receipts per person. "
                   "Private transfers to Descendants and the public family transfer are assigned to adults with children.\n"
                   "- **Hours:** Italy, ISTAT (2014 hours) at €7.45 per hour; South Korea, net balance of the 2024 time accounts. Japan, official account for 2021 (¥14.418 trillion), and Costa Rica, Central Bank, 2022 (₡1.28 trillion, read in the press), brought to the profile year by the number of children and by prices; all care is assigned to adults with children.\n"
                   "- Asset income is not included. Years differ across countries. Do not compare levels across currencies.\n"
                   "- Costa Rica's fertility rate (1.12) comes from INEC via the press; the UN estimates 1.31 for 2025."),
        "fontes": "Sources: ",
    },
}

st.set_page_config(page_title="ainu.systems — Contas por coorte", layout="wide")
lang = seletor_idioma()
exigir_login(lambda k: ts(k, lang))
PT = lang == "pt"
L = TEXTOS["pt" if PT else "en"]


def num(v: float, casas: int, sinal: bool = False) -> str:
    s = f"{abs(v):,.{casas}f}"
    if PT:
        s = s.replace(",", "_").replace(".", ",").replace("_", ".")
    if round(v, casas) == 0:
        return f"{0:.{casas}f}".replace(".", "," if PT else ".")
    return ("−" if v < 0 else "+" if sinal else "") + s


def dinheiro(iso: str, valor: float) -> str:
    """valor em unidades da moeda -> "€ 11,0 mil", "₩ 415 milhões"."""
    a = abs(valor)
    if a >= 1e12:
        q, nome = valor / 1e12, L["trilhoes"]
    elif a >= 1e9:
        q, nome = valor / 1e9, L["bilhoes"]
    elif a >= 1e6:
        q = valor / 1e6
        nome = L["milhao"] if abs(q) < 2 else L["milhoes"]
    elif a >= 1e3:
        q, nome = valor / 1e3, L["mil"]
    else:
        q, nome = valor, ""
    casas = 0 if abs(q) >= 100 or not nome else 1 if abs(q) >= 10 else 2
    corpo = f"{SIMBOLO[iso]} {num(q, casas)}" if PT else f"{SIMBOLO[iso]}{num(q, casas)}"
    return f"{corpo} {nome}".strip().replace(" ", " ")


def da_unidade(iso: str, v: float) -> str:
    return dinheiro(iso, v * C.UNIDADE[iso])


def tabela(cabecalho, linhas) -> str:
    sep = "|:--|" + "--:|" * (len(cabecalho) - 1)
    return "\n".join(["| " + " | ".join(cabecalho) + " |", sep] + ["| " + " | ".join(l) + " |" for l in linhas])


@st.cache_data(show_spinner=False)
def _contas(iso: str):
    return C.por_pessoa(iso), C.casal(iso), C.quem_poe(iso), C.razoes(iso), C.restituicao_total(iso), C.casal_salario_proprio(iso)


CONTAS = {iso: _contas(iso) for iso in C.PAISES}
ANO = {iso: C.base()["paises"][iso]["ano"] for iso in C.PAISES}
NOMES = [f"{nome_pais(i, lang)} {ANO[i]}" for i in C.PAISES]

st.title(L["titulo"])
st.markdown(L["intro"])
st.info(L["aviso"])
st.caption(L["cortes"])

# ---------------------------------------------------------------- 1. saldos
st.subheader(L["h1"])
modo = L["modos"].index(st.radio(L["modo"], L["modos"], horizontal=True))
chave = ("saldo", "estado")[modo]
positivo, negativo = L["leg"][modo]
st.markdown(
    f"<span style='color:{AZUL}'>■</span> {positivo} &nbsp;&nbsp; <span style='color:{VERMELHO}'>■</span> {negativo}. {L['cada_escala']}",
    unsafe_allow_html=True,
)


def grafico(iso: str):
    p = CONTAS[iso][0]
    valores = [p[g][chave] for g in C.POSICOES]
    folga = (max(valores + [0]) - min(valores + [0])) * 0.18
    fig = go.Figure(go.Bar(
        x=[L["pos_curto"][g] for g in C.POSICOES], y=valores, marker=dict(color=[AZUL if v >= 0 else VERMELHO for v in valores], cornerradius=4),
        text=[num(v, CASAS[iso], True) for v in valores], textposition="outside", cliponaxis=False, width=0.55,
        customdata=[[L["pos"][g], da_unidade(iso, p[g][chave])] for g in C.POSICOES], hovertemplate="%{customdata[0]}: %{customdata[1]}<extra></extra>",
    ))
    titulo = f"{nome_pais(iso, lang)}, {ANO[iso]} · {L['unid'][iso]}"
    if modo == 0 and iso in C.SEM_IDOSOS:
        titulo += " ¹"
    fig.add_hline(y=0, line_color="#8a8f98", line_width=1)
    fig.update_layout(title=dict(text=titulo, font=dict(size=14)), height=330, margin=dict(l=10, r=10, t=44, b=10), showlegend=False,
                      yaxis=dict(visible=False, range=[min(valores + [0]) - folga, max(valores + [0]) + folga]), xaxis=dict(tickangle=0))
    return fig


for par in (C.PAISES[:2], C.PAISES[2:]):               # em linhas, para a ordem se manter no celular
    for coluna, iso in zip(st.columns(2), par):
        with coluna:
            st.plotly_chart(grafico(iso), use_container_width=True, config={"displayModeBar": False}, key=f"saldo_{iso}")
if modo == 0:
    st.caption(f"¹ {L['sem_idosos']}.")
st.markdown(L["leitura"][modo])

# ---------------------------------------------------------------- 2. Narayama invertido
st.subheader(L["h2"])
linhas = []
for k, rotulo in L["r"].items():
    cel = []
    for iso in C.PAISES:
        v = CONTAS[iso][3][k]
        if v is None:
            cel.append(L["nd"])
            continue
        marca = " ¹" if iso in C.SEM_IDOSOS and k in ("recebido_total_a_d", "saldo_negativo_u_s") else ""
        cel.append(num(v, 2 if iso == "KOR" and k == "estado_saldo_a_d" else 1) + marca)
    linhas.append([rotulo] + cel)
st.markdown(tabela([L["razao"]] + NOMES, linhas))
st.caption(f"¹ {L['sem_idosos']}.")
st.markdown(L["h2_nota"])

# ---------------------------------------------------------------- 3. conta completa
st.subheader(L["h3"])
iso = st.selectbox(L["pais"], C.PAISES, format_func=lambda c: nome_pais(c, lang))
p = CONTAS[iso][0]


def celula(g: str, k: str) -> str:
    v = p[g][k]
    if v is None:
        return L["no_saldo"] if iso == "KOR" and k in ("imp", "entrega") else L["nd"]
    return num(v, CASAS[iso], k in ("estado", "saldo"))


st.markdown(tabela([f"{L['conta']} ({L['unid'][iso]})"] + [L["pos"][g] for g in C.POSICOES],
                   [[rotulo] + [celula(g, k) for g in C.POSICOES] for k, rotulo in L["linhas"].items()]))
if iso == "KOR":
    st.caption(L["kor_nota"])

# ---------------------------------------------------------------- 4. casal
st.subheader(L["h4"])
st.markdown(L["h4_intro"])


def com_pct(i: str, v, total: float) -> str:
    return f"{da_unidade(i, v)} ({num(100 * v / total, 1)}%)"


def linha_casal(chave_linha: str, i: str) -> str:
    c = CONTAS[i][1]
    marca = " ¹" if c["sem_idosos"] else ""
    if chave_linha == "tft":
        return num(C.TFT[i], 2)
    if chave_linha == "renda":
        return da_unidade(i, c["renda"])
    if chave_linha == "din":
        return com_pct(i, c["din"], c["renda"])
    if chave_linha == "horas":
        if c["horas"] is None:
            return L["nd"]
        extra = f"; {num(c['h_filhos'], 0)} h" if c["h_filhos"] else ""
        return com_pct(i, c["horas"], c["renda"]) + extra
    if chave_linha == "idosos":
        if c["idosos"] is None:
            return L["nd"]
        if c["idosos"] == 0:
            return L["zero_saldo"]
        return com_pct(i, c["idosos"], c["renda"]) + f"; {num(c['h_idosos'], 0)} h"
    if chave_linha == "base":
        return da_unidade(i, c["base"]) + marca
    if chave_linha == "pct":
        return f"{num(100 * c['base'] / c['renda'], 1)}%{marca}"
    if chave_linha == "n":
        return num(c["filhos_por_casal"], 2)
    return f"{num(100 * c['com_filho'] / c['renda'], 1)}%"


st.markdown(tabela([L["comp"]] + NOMES, [[rotulo] + [linha_casal(k, i) for i in C.PAISES] for k, rotulo in L["c"].items()]))
st.caption(f"¹ {L['sem_idosos']}.")


def hora(i: str, v: float) -> str:
    q = num(v, 2 if i == "ITA" else 0)
    return f"{SIMBOLO[i]} {q}".replace(" ", "\u00a0") if PT else f"{SIMBOLO[i]}{q}"


def linha_precos(k: str, i: str) -> str:
    g = CONTAS[i][5]
    if k == "horas":
        return f"{num(g['horas'], 0)} h"
    if k == "parte":
        f = [num(100 * x, 0) for x in g["parte_mulher"]]
        return L["filhos_idosos"].format(a=f[0], b=f[1]) if len(f) == 2 else f"{f[0]}%"
    if k == "w_c":
        return hora(i, g["salario"]["contratacao"])
    if k == "w_p":
        return f"{hora(i, g['salario']['mulher'])} / {hora(i, g['salario']['homem'])}"
    conta = g["contratacao" if k.endswith("_c") else "proprio"]
    if k.startswith("v_"):
        return da_unidade(i, conta["valor"])
    if k.startswith("p_"):
        return f"{num(conta['pct'], 1)}%"
    return da_unidade(i, conta["simetria_mes"])


st.markdown(f"#### {L['g_titulo']}")
st.markdown(L["g_intro"])
cabecalho = [n + (f" ({L['g_simulacao']})" if CONTAS[i][5]["origem"] == "emprestadas" else "") for n, i in zip(NOMES, C.PAISES)]
st.markdown(tabela([L["comp"]] + cabecalho, [[rotulo] + [linha_precos(k, i) for i in C.PAISES] for k, rotulo in L["g"].items()]))
gi = CONTAS["ITA"][5]
st.markdown(L["g_frase"].format(c=da_unidade("ITA", gi["contratacao"]["simetria_mes"]), p=da_unidade("ITA", gi["proprio"]["simetria_mes"])))
st.caption(L["g_notas"])

# ---------------------------------------------------------------- 5. simetria
st.subheader(L["h5"])
st.latex(L["formula"])


def linha_simetria(k: str, i: str) -> str:
    c = CONTAS[i][1]
    if k == "ano":
        return da_unidade(i, c["simetria"]) + (" ¹" if c["sem_idosos"] else "")
    if k == "faixa":
        return f"{da_unidade(i, c['simetria_min'])} {L['a']} {da_unidade(i, c['simetria_max'])}"
    if k == "mes":
        return da_unidade(i, c["simetria_mes"])
    if k == "tot":
        return da_unidade(i, c["simetria_23_anos"])
    if k == "hoje":
        return L["nd"] if c["hoje"] is None else f"{da_unidade(i, c['hoje'])} (ρ ≈ {num(c['rho_hoje'], 2)})"
    return dinheiro(i, CONTAS[i][4])


st.markdown(tabela([L["comp"]] + NOMES, [[rotulo] + [linha_simetria(k, i) for i in C.PAISES] for k, rotulo in L["s"].items()]))
st.caption(f"¹ {L['sem_idosos']}.")
ita = CONTAS["ITA"][1]
st.markdown(L["frase"].format(deve=da_unidade("ITA", ita["simetria_mes"]), hoje=da_unidade("ITA", ita["hoje"] / 12)))

# ---------------------------------------------------------------- 6. quem põe
st.subheader(L["h6"])
st.markdown(L["h6_intro"])
linhas = []
for g in ("U", "S", "A", "D"):
    linhas.append([L["pos"][g]] + [num(CONTAS[i][2][g], 0) for i in C.PAISES])
st.markdown(tabela([""] + NOMES, linhas))

with st.expander(L["exp"]):
    st.markdown(L["metodo"])
st.caption(L["fontes"] + " · ".join(f"[{pt if PT else en}]({url})" for pt, en, url in C.FONTES.values()))
