"""
ainu.systems — Contas Nacionais por Nascimentos (Diretório de países), beta.

Página só para usuários logados. Mostra as fichas dos 11 países do AINU.Systems com as mesmas páginas da prévia do Diretório
(scripts/diretorio/gerar_fichas.py, modo embutido), a partir dos JSON de data/diretorio/publicavel/. Rodapé de fontes e
referências em cada ficha.

Terceira aba: ficha econômica da URSS (ITA, JPN, KOR, CRI), unidades sem filhos e com filhos, calculada em src/ficha_urss.py (test_ficha_urss.py).
"""

import sys
from pathlib import Path

import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts" / "diretorio"))

from src import ficha_urss as U
from src.auth import exigir_login
from src.i18n import nome_pais, seletor_idioma
from src.i18n_simulacao import ts

def mostrar_html(h: str, altura: int) -> None:
    """HTML gerado por nós (dados do Diretório) num iframe: st.iframe nas versões novas do Streamlit, components.html nas antigas."""
    if hasattr(st, "iframe"):
        st.iframe(h, height=altura)
    else:
        import streamlit.components.v1 as components
        components.html(h, height=altura, scrolling=True)


st.set_page_config(page_title="ainu.systems — Contas Nacionais por Nascimentos", layout="wide")
lang = seletor_idioma()
exigir_login(lambda k: ts(k, lang))

ISO = ["ITA", "KOR", "JPN", "MEX", "ARG", "BRA", "USA", "IND", "NGA", "FRA", "CHN"]

try:
    import gerar_fichas as G
    G.EMBED = True
    G.carregar()
    ok = True
except Exception:  # dados ausentes: avisa e não quebra
    ok = False

t = G.T[lang if lang in G.T else "pt"] if ok else {"titulo": "Contas Nacionais por Nascimentos", "x_sem": "Os dados do Diretório ainda não foram liberados neste ambiente."}
st.title(t["titulo"])
if not ok:
    st.warning(t["x_sem"])
    st.stop()
if lang != "pt":
    st.caption(t["aviso_texto_pt"])

# ---------------------------------------------------------------------------
# Ficha econômica da URSS (cálculo em src/ficha_urss.py). Textos em PT e EN; os demais idiomas veem o texto em inglês.
# ---------------------------------------------------------------------------
TEXTOS_URSS = {
    "pt": {
        "aba": "Ficha econômica da URSS",
        "intro": ("Unidades **sem filhos** e unidades **com filhos** são unidades econômicas diferentes e aparecem em blocos separados. "
                  "Gasto e tempo são dados observados; empregos e anos de trabalho adulto são cálculos. Leitura complementar: não integra o working paper."),
        "sem": "Sem filhos", "com": "Com filhos", "ordem": "1 · 2 · 3",
        "e_adulto": "Empregos por ano\\*, por adulto", "g_sem": "Gasto por mês, avulso / dupla", "t_sem": "Sem remuneração da dupla, homem / mulher, por dia",
        "e_filhos": "Empregos por ano\\*, pelos filhos", "g_com": "Gasto por mês do domicílio", "t_com": "Sem remuneração, homem / mulher, por dia",
        "anos": "Anos de trabalho adulto para criar (0 a 25)",
        "nd": "n/d",
        "nr": ("\\* **NR:** empregos brutos sustentados em um ano pelo consumo, diretos e indiretos (cadeia nacional de fornecedores). Não inclui induzidos. "
               "Teto de demanda, simulado. Japão: mesmo método; não está no working paper."),
        "notas": ("**n/d:** não disponível. **Anos de trabalho adulto:** anos de renda do trabalho de um adulto médio (26 a 64 anos) que cobrem o que o filho consome "
                  "(família e Estado) e não ganha, de 0 a 25 anos. O perfil NTA é a média por criança: os valores de 2 e 3 filhos são múltiplos.\n\n"
                  "¹ 2013–2014, casais, ocupados em tempo integral. ² 2021, casais com filho menor de 6 anos. ³ 2024, casais com membro em idade pré-escolar. "
                  "⁴ 2025; sem filhos, pessoa de referência de 35 a 64 anos; com filhos, todas as idades; o terceiro valor é de três filhos ou mais. "
                  "As definições de tempo não são comparáveis entre países."),
        "fontes": "Fontes: ONU (WPP 2024); NTA (Itália 2008, Japão 2019, Coreia do Sul 2024 pelo KOSIS, Costa Rica 2013); OCDE ICIO 2019 e ILOSTAT. ",
    },
    "en": {
        "aba": "URSS economic sheet",
        "intro": ("Units **without children** and units **with children** are different economic units and are shown in separate blocks. "
                  "Spending and time use are observed data; jobs and years of adult work are calculations. Complementary reading: not part of the working paper."),
        "sem": "Without children", "com": "With children", "ordem": "1 · 2 · 3",
        "e_adulto": "Jobs per year\\*, per adult", "g_sem": "Monthly spending, single adult / couple", "t_sem": "Couple's unpaid work, man / woman, per day",
        "e_filhos": "Jobs per year\\*, through the children", "g_com": "Monthly household spending", "t_com": "Unpaid work, man / woman, per day",
        "anos": "Years of adult work to raise them (ages 0 to 25)",
        "nd": "n/a",
        "nr": ("\\* **Note:** gross jobs supported in one year by consumption, direct and indirect (domestic supply chain). Induced jobs are not included. "
               "Demand ceiling, simulated. Japan: same method; not in the working paper."),
        "notas": ("**n/a:** not available. **Years of adult work:** years of labour income of an average adult (ages 26 to 64) that cover what the child consumes "
                  "(family and State) and does not earn, from age 0 to 25. The NTA profile is the average per child: the values for 2 and 3 children are multiples.\n\n"
                  "¹ 2013–2014, couples, employed full time. ² 2021, couples with a child under 6. ³ 2024, couples with a preschool-age household member. "
                  "⁴ 2025; without children, reference person aged 35 to 64; with children, all ages; the third value is for three or more children. "
                  "Time-use definitions are not comparable across countries."),
        "fontes": "Sources: UN (WPP 2024); NTA (Italy 2008, Japan 2019, South Korea 2024 via KOSIS, Costa Rica 2013); OECD ICIO 2019 and ILOSTAT. ",
    },
}
NOTA_TEMPO = {"ITA": "¹", "JPN": "²", "KOR": "³"}


@st.cache_data(show_spinner=False)
def _ficha_urss(iso: str) -> dict:
    return U.ficha(iso)


def aba_urss(idioma: str) -> None:
    pt = idioma == "pt"
    L = TEXTOS_URSS["pt" if pt else "en"]

    def num(v: float, casas: int) -> str:
        s = f"{v:.{casas}f}"
        return s.replace(".", ",") if pt else s

    def serie(vs, casas: int) -> str:
        return " · ".join(num(v, casas) for v in vs)

    def dinheiro(v: int) -> str:
        s = f"{v:,}"
        return f"€ {s.replace(',', '.')}" if pt else f"€{s}"          # espaço não separável: o valor não quebra no meio

    def tempo(par, iso: str) -> str:
        return f"{par[0]} / {par[1]} {NOTA_TEMPO[iso]}" if par else L["nd"]

    def tabela(titulo: str, linhas) -> str:
        return "\n".join([f"| {titulo} | |", "|:--|--:|"] + [f"| {k} | {v} |" for k, v in linhas])

    st.markdown(L["intro"])
    colunas = st.columns(2)
    for n, iso in enumerate(U.PAISES):
        f = _ficha_urss(iso)
        g = f["gasto"]
        with colunas[n % 2], st.container(border=True):
            st.subheader(nome_pais(iso, idioma))
            st.markdown(tabela(L["sem"], [
                (L["e_adulto"], num(f["empregos_adulto"], 2)),
                (L["g_sem"], f"{dinheiro(g['avulso'])} / {dinheiro(g['dupla'])} ⁴" if g else L["nd"]),
                (L["t_sem"], tempo(f["tempo_dupla"], iso)),
            ]))
            st.markdown(tabela(f"{L['com']} ({L['ordem']})", [
                (L["e_filhos"], serie(f["empregos_filhos"], 2)),
                (L["g_com"], " · ".join(dinheiro(v) for v in g["filhos"]) + " ⁴" if g else L["nd"]),
                (L["t_com"], tempo(f["tempo_filhos"], iso)),
                (L["anos"], serie(f["anos_trabalho"], 1)),
            ]))
    st.markdown(L["nr"])
    st.markdown(L["notas"])
    st.caption(L["fontes"] + " · ".join(f"[{nome}]({url})" for nome, url in U.FONTES.values()))


aba1, aba2, aba3 = st.tabs([t["tabela"], t["x_ficha"], TEXTOS_URSS["pt" if lang == "pt" else "en"]["aba"]])


def notas_do_diretorio() -> None:
    """Avisos que valem para as fichas do Diretório (só dados levantados), não para a ficha da URSS, que também tem cálculos."""
    st.caption(ts("dados_abertos_nota", lang))
    st.caption(t["x_nota_app"])


with aba1:
    notas_do_diretorio()
    mostrar_html(G.html_indice(lang), 1500)
with aba2:
    notas_do_diretorio()
    iso = st.selectbox(t["x_pais"], ISO, format_func=lambda c: nome_pais(c, lang))
    mostrar_html(G.html_ficha(iso, lang), 2400)
with aba3:
    aba_urss(lang)
