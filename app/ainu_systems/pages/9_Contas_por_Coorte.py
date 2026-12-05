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
        "aviso": ("Leitura complementar: não integra o working paper. A divisão dos adultos entre **com e sem filhos é simulada**; Japão e Costa Rica "
                  "não têm horas sem remuneração; a Coreia do Sul publica as transferências em saldo. Cada país está na sua moeda e no seu ano."),
        "cortes": "Descendentes: 0 a 22 anos (Japão, 0 a 24). Estruturadores: 23 a 60 (Japão, 25 a 62), com e sem filhos. Ascendentes: 61 ou mais (Japão, 63 ou mais).",
        "pos": {"D": "Descendentes", "U": "URSS com filhos", "S": "Adultos sem filhos", "A": "Ascendentes"},
        "pos_curto": {"D": "Descen-<br>dentes", "U": "URSS com<br>filhos", "S": "Adultos<br>sem filhos", "A": "Ascen-<br>dentes"},
        "unid": {"ITA": "mil €", "KOR": "milhões de ₩", "JPN": "milhões de ¥", "CRI": "milhões de ₡"},
        "nd": "n/d", "no_saldo": "no saldo", "sem_horas": "sem horas", "so_dinheiro": "só dinheiro",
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
                   "- **Horas:** Itália, ISTAT (horas de 2014) a € 7,45 por hora; Coreia do Sul, saldo das contas de tempo de 2024. Japão e Costa Rica: n/d.\n"
                   "- A renda de ativos não entra. Os anos diferem entre países e da ficha econômica da URSS (Itália 2008). Não comparar níveis entre moedas.\n"
                   "- A taxa de fecundidade da Costa Rica (1,12) vem do INEC via imprensa; a ONU estima 1,31 para 2025."),
        "fontes": "Fontes: ",
    },
    "en": {
        "titulo": "Accounts by cohort and by couple",
        "intro": ("What each position in the life cycle **receives, gives and keeps**, how much the couple invests in the next generation and how much society, "
                  "through the State, owes back to it. Italy (2023), South Korea (2024), Japan (2019) and Costa Rica (2013)."),
        "aviso": ("Complementary reading: not part of the working paper. The split of adults into **with and without children is simulated**; Japan and Costa Rica "
                  "have no unpaid hours; South Korea publishes transfers on a net basis. Each country is in its own currency and year."),
        "cortes": "Descendants: ages 0 to 22 (Japan, 0 to 24). Structurers: 23 to 60 (Japan, 25 to 62), with and without children. Ascendants: 61 and over (Japan, 63 and over).",
        "pos": {"D": "Descendants", "U": "URSS with children", "S": "Adults without children", "A": "Ascendants"},
        "pos_curto": {"D": "Descen-<br>dants", "U": "URSS with<br>children", "S": "Childless<br>adults", "A": "Ascen-<br>dants"},
        "unid": {"ITA": "€ thousand", "KOR": "₩ million", "JPN": "¥ million", "CRI": "₡ million"},
        "nd": "n/a", "no_saldo": "in net", "sem_horas": "no hours", "so_dinheiro": "money only",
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
                   "- **Hours:** Italy, ISTAT (2014 hours) at €7.45 per hour; South Korea, net balance of the 2024 time accounts. Japan and Costa Rica: n/a.\n"
                   "- Asset income is not included. Years differ across countries and from the URSS economic sheet (Italy 2008). Do not compare levels across currencies.\n"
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
    return C.por_pessoa(iso), C.casal(iso), C.quem_poe(iso), C.razoes(iso), C.restituicao_total(iso)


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
    if modo == 0 and iso not in C.COM_HORAS:
        titulo += f" ({L['sem_horas']})"
    fig.add_hline(y=0, line_color="#8a8f98", line_width=1)
    fig.update_layout(title=dict(text=titulo, font=dict(size=14)), height=330, margin=dict(l=10, r=10, t=44, b=10), showlegend=False,
                      yaxis=dict(visible=False, range=[min(valores + [0]) - folga, max(valores + [0]) + folga]), xaxis=dict(tickangle=0))
    return fig


for par in (C.PAISES[:2], C.PAISES[2:]):               # em linhas, para a ordem se manter no celular
    for coluna, iso in zip(st.columns(2), par):
        with coluna:
            st.plotly_chart(grafico(iso), use_container_width=True, config={"displayModeBar": False}, key=f"saldo_{iso}")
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
        marca = " ¹" if iso not in C.COM_HORAS and k in ("recebido_total_a_d", "saldo_negativo_u_s") else ""
        cel.append(num(v, 2 if iso == "KOR" and k == "estado_saldo_a_d" else 1) + marca)
    linhas.append([rotulo] + cel)
st.markdown(tabela([L["razao"]] + NOMES, linhas))
st.caption(f"¹ {L['sem_horas']}.")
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
    marca = " ¹" if c["so_dinheiro"] else ""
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
    return f"{num(100 * c['com_filho'] / c['renda'], 1)}%{marca}"


st.markdown(tabela([L["comp"]] + NOMES, [[rotulo] + [linha_casal(k, i) for i in C.PAISES] for k, rotulo in L["c"].items()]))
st.caption(f"¹ {L['so_dinheiro']}.")

# ---------------------------------------------------------------- 5. simetria
st.subheader(L["h5"])
st.latex(L["formula"])


def linha_simetria(k: str, i: str) -> str:
    c = CONTAS[i][1]
    if k == "ano":
        return da_unidade(i, c["simetria"]) + (" ¹" if c["so_dinheiro"] else "")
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
st.caption(f"¹ {L['so_dinheiro']}.")
ita = CONTAS["ITA"][1]
st.markdown(L["frase"].format(deve=da_unidade("ITA", ita["simetria_mes"]), hoje=da_unidade("ITA", ita["hoje"] / 12)))

# ---------------------------------------------------------------- 6. quem põe
st.subheader(L["h6"])
st.markdown(L["h6_intro"])
linhas = []
for g in ("U", "S", "A", "D"):
    linhas.append([L["pos"][g]] + [num(CONTAS[i][2][g], 0) for i in C.PAISES])
st.markdown(tabela([""] + [n + ("" if i in C.COM_HORAS else " ¹") for n, i in zip(NOMES, C.PAISES)], linhas))
st.caption(f"¹ {L['sem_horas']}.")

with st.expander(L["exp"]):
    st.markdown(L["metodo"])
st.caption(L["fontes"] + " · ".join(f"[{pt if PT else en}]({url})" for pt, en, url in C.FONTES.values()))
