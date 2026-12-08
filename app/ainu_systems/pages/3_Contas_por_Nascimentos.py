"""
ainu.systems — Contas Nacionais por Nascimentos (Diretório de países), beta.

Página só para usuários logados. Mostra as fichas dos 11 países do AINU.Systems com as mesmas páginas da prévia do Diretório
(scripts/diretorio/gerar_fichas.py, modo embutido), a partir dos JSON de data/diretorio/publicavel/. Rodapé de fontes e
referências em cada ficha.

Terceira aba: ficha econômica da URSS (ITA, JPN, KOR, CRI), unidades sem filhos e com filhos, contas por ano de cada unidade e
idoso avulso, calculada em src/ficha_urss.py (test_ficha_urss.py).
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
    st.divider()
    contas_urss(idioma)


# ---------------------------------------------------------------------------
# Contas por ano de cada unidade e idoso avulso (mesma aba). Textos em PT e EN.
# ---------------------------------------------------------------------------
TEXTOS_CONTAS = {
    "pt": {
        "titulo": "Contas por ano, em dinheiro",
        "intro": ("O que cada unidade ganha com o trabalho, quanto vai para os filhos e quanto fica para os adultos. "
                  "A renda é a média de um adulto de 35 a 64 anos e é a mesma com ou sem filhos: a fonte não separa as duas situações."),
        "unid": {"ITA": "€ mil", "JPN": "¥ milhões", "KOR": "₩ milhões", "CRI": "₡ milhões"},
        "ano": "Perfil NTA de {ano}. Valores em {unid} por ano.",
        "sem": "Sem filhos", "com": "Com filhos", "avulso": "Avulso", "dupla": "Dupla",
        "ganha": "Ganha com o trabalho", "vai": "Vai para os filhos", "parte": "Parte do que ganha", "fica": "Fica para os adultos",
        "fica_ad": "Fica por adulto", "filhos": ("1 filho", "2 filhos", "3 filhos"),
        "horas_t": "Horas sem pagamento com os filhos, por ano",
        "homem": "Homem", "mulher": "Mulher", "casal": "Casal", "valor": "Valor das horas",
        "horas_def": {
            "ITA": "Horas a mais do casal com filhos em relação ao casal sem filhos, ambos ocupados em tempo integral (2013–2014). Valor a € 7,45 por hora, mínimo contratual da babá (CCNL, 2026).",
            "KOR": "Horas a mais do casal com criança em idade pré-escolar em relação ao casal sem (2024). O grupo sem inclui filhos maiores. Valor a ₩ 12.180 por hora, tarifa do serviço público de cuidado infantil (2025).",
            "JPN": "Somente cuidado de filhos, casal com filho menor de 6 anos (2021). Valor a ¥ 1.309 por hora, salário de cuidadores infantis (pesquisa estrutural de salários).",
            "CRI": "Cuidado de menores de 12 anos, por pessoa, sem separar por domicílio (2022, via imprensa). Valor: n/d.",
        },
        "ate": " a ",
        "conf": "**Conferência, por filho e por mês:** nesta conta, {calc}. Gasto observado: {obs}.",
        "conf_obs": {"ITA": "{v} por filho (Banca d'Italia, 2017–2020)", "JPN": "{v}, primeiro filho (NCCHD, 2024)",
                     "KOR": "{v} por domicílio com criança pequena (pesquisa de creches, 2024)"},
        "notas": ("**Vai para os filhos:** consumo médio NTA de 0 a 25 anos vezes a parte do consumo das crianças paga pela família, medida nas contas de transferências: "
                  "Itália 57,7% (2023, aplicada ao perfil de 2008), Japão 40,8% (2019, medida de 0 a 24 anos), Coreia do Sul 51,1% (2024, saldo das transferências) "
                  "e Costa Rica 61,4% (2013). Dois e três filhos são múltiplos. "
                  "**Fica para os adultos:** o que sobra depois dos filhos; inclui o consumo dos próprios adultos, tributos e poupança."),
        "idoso": "Idoso avulso (65 anos ou mais), por ano",
        "idoso_intro": "Média de uma pessoa de 65 anos ou mais. A fonte não separa quem vive só de quem vive acompanhado.",
        "perfil": "Perfil NTA", "renda": "Ganha com o trabalho", "consumo": "Consome (família e Estado)", "falta": "Falta",
        "coberto": "Coberto pelo próprio trabalho", "razao": "Falta, em anos de renda de um adulto", "sos": "Vive só (65 anos ou mais)",
        "cuidado": "Cuidado sem pagamento a idosos, por tipo de unidade",
        "pessoas": "{n} pessoas", "domicilios": "{n} domicílios", "dos": "{p}% dos 65+", "mulheres": "{p}% mulheres", "dois_tercos": "2 em cada 3 mulheres",
        "mi": "mi", "mil": "mil",
        "idoso_notas": ("Valores na moeda e no ano de cada perfil (Itália em € mil; Japão, Coreia do Sul e Costa Rica em milhões). "
                        "Itália: parcela dos 65+ que vivem sós, n/d; entre os de 75 anos ou mais que vivem sós, 53,8% recebem alguma ajuda e 43,3% ajuda informal (ISTAT, 2024). "
                        "Coreia do Sul e Costa Rica: contagens divulgadas pela imprensa a partir do censo 2025 e da ENAHO 2024."),
        "fontes": "Fontes: NTA (perfis acima); ",
    },
    "en": {
        "titulo": "Annual accounts, in money",
        "intro": ("What each unit earns from work, how much goes to the children and how much stays with the adults. "
                  "Income is the average for an adult aged 35 to 64 and is the same with or without children: the source does not separate the two."),
        "unid": {"ITA": "€ thousand", "JPN": "¥ million", "KOR": "₩ million", "CRI": "₡ million"},
        "ano": "NTA profile of {ano}. Values in {unid} per year.",
        "sem": "Without children", "com": "With children", "avulso": "Single adult", "dupla": "Couple",
        "ganha": "Earns from work", "vai": "Goes to the children", "parte": "Share of earnings", "fica": "Stays with the adults",
        "fica_ad": "Stays per adult", "filhos": ("1 child", "2 children", "3 children"),
        "horas_t": "Unpaid hours with the children, per year",
        "homem": "Man", "mulher": "Woman", "casal": "Couple", "valor": "Value of the hours",
        "horas_def": {
            "ITA": "Extra hours of couples with children compared with couples without, both employed full time (2013–2014). Valued at €7.45 per hour, the contract minimum for a babysitter (CCNL, 2026).",
            "KOR": "Extra hours of couples with a preschool-age child compared with couples without (2024). The group without includes older children. Valued at ₩12,180 per hour, the public childcare service fee (2025).",
            "JPN": "Childcare only, couples with a child under 6 (2021). Valued at ¥1,309 per hour, childcare workers' pay (wage structure survey).",
            "CRI": "Care of children under 12, per person, not split by household type (2022, via the press). Value: n/a.",
        },
        "ate": " to ",
        "conf": "**Check, per child per month:** in this account, {calc}. Observed spending: {obs}.",
        "conf_obs": {"ITA": "{v} per child (Banca d'Italia, 2017–2020)", "JPN": "{v}, first child (NCCHD, 2024)",
                     "KOR": "{v} per household with a young child (childcare survey, 2024)"},
        "notas": ("**Goes to the children:** average NTA consumption from age 0 to 25 times the share of children's consumption paid by the family, measured in the transfer accounts: "
                  "Italy 57.7% (2023, applied to the 2008 profile), Japan 40.8% (2019, measured for ages 0 to 24), South Korea 51.1% (2024, net transfers) "
                  "and Costa Rica 61.4% (2013). Two and three children are multiples. "
                  "**Stays with the adults:** what is left after the children; it includes the adults' own consumption, taxes and saving."),
        "idoso": "Older person living alone (65 and over), per year",
        "idoso_intro": "Average for a person aged 65 or over. The source does not separate those who live alone from those who do not.",
        "perfil": "NTA profile", "renda": "Earns from work", "consumo": "Consumes (family and State)", "falta": "Shortfall",
        "coberto": "Covered by own work", "razao": "Shortfall, in years of one adult's earnings", "sos": "Lives alone (65 and over)",
        "cuidado": "Unpaid elder care, by type of unit",
        "pessoas": "{n} people", "domicilios": "{n} households", "dos": "{p}% of 65+", "mulheres": "{p}% women", "dois_tercos": "2 in 3 are women",
        "mi": "million", "mil": "thousand",
        "idoso_notas": ("Values in each profile's currency and year (Italy in € thousand; Japan, South Korea and Costa Rica in millions). "
                        "Italy: share of 65+ living alone, n/a; among people aged 75 or over living alone, 53.8% receive some help and 43.3% informal help (ISTAT, 2024). "
                        "South Korea and Costa Rica: counts reported by the press from the 2025 census and the 2024 ENAHO survey."),
        "fontes": "Sources: NTA (profiles above); ",
    },
}
ESCALA_CONTAS = {"ITA": (1e3, 1), "JPN": (1e6, 2), "KOR": (1e6, 1), "CRI": (1e6, 2)}          # (divisor, casas)
FONTE_ISTAT_AJUDA = ("ISTAT, Aiuti dati e ricevuti (2024)", "https://www.istat.it/wp-content/uploads/2026/07/StatisticaReport_Aiuti-dati-e-ricevuti.pdf")


@st.cache_data(show_spinner=False)
def _contas(iso: str) -> dict:
    return {"u": U.contas_unidades(iso), "a": U.idoso_avulso(iso)}


def contas_urss(idioma: str) -> None:
    pt = idioma == "pt"
    L = TEXTOS_CONTAS["pt" if pt else "en"]
    nd = TEXTOS_URSS["pt" if pt else "en"]["nd"]

    def num(v: float, casas: int = 0) -> str:
        s = f"{v:,.{casas}f}"
        return s.translate(str.maketrans(",.", ".,")) if pt else s

    def faixa(par, divisor: float, casas: int) -> str:
        a, b = (num(v / divisor, casas) for v in par)
        return a if a == b else f"{a}–{b}"

    def moeda(iso: str, v: float) -> str:
        """Valor com símbolo e ordem de grandeza (para frases)."""
        s = U.MOEDA[iso][0]
        if v >= 1e6:
            t = f"{num(v / 1e6, 2)} {L['mi']}"
        elif v >= 1e4:
            t = f"{num(v / 1e3, 1)} {L['mil']}"
        else:
            t = num(v)
        return f"{s} {t}" if pt else f"{s}{t}"

    def tabela(cabecalho, linhas) -> str:
        topo = ["| " + " | ".join(cabecalho) + " |", "|:--|" + "--:|" * (len(cabecalho) - 1)]
        return "\n".join(topo + ["| " + " | ".join(linha) + " |" for linha in linhas])

    st.subheader(L["titulo"])
    st.markdown(L["intro"])
    abas = st.tabs([nome_pais(iso, idioma) for iso in U.PAISES])
    for aba, iso in zip(abas, U.PAISES):
        u = _contas(iso)["u"]
        d, c = ESCALA_CONTAS[iso]
        v = lambda x, d=d, c=c: num(x / d, c)
        with aba:
            st.caption(L["ano"].format(ano=u["ano"], unid=L["unid"][iso]))
            esq, dir_ = st.columns([2, 3])
            with esq:
                st.markdown(tabela([f"**{L['sem']}**", L["avulso"], L["dupla"]], [
                    [L["ganha"], v(u["avulso"]), v(u["dupla"])],
                    [L["vai"], "0", "0"],
                    [L["fica"], v(u["avulso"]), v(u["dupla"])],
                    [L["fica_ad"], v(u["avulso"]), v(u["avulso"])],
                ]))
            with dir_:
                fs = u["filhos"]
                st.markdown(tabela([f"**{L['com']}**", *L["filhos"]], [
                    [L["ganha"], *[v(u["dupla"])] * 3],
                    [L["vai"], *[faixa(f["investe"], d, c) for f in fs]],
                    [L["parte"], *[faixa(f["parte"], 1, 0) + "%" for f in fs]],
                    [L["fica"], *[faixa(f["fica"], d, c) for f in fs]],
                    [L["fica_ad"], *[faixa(f["fica_adulto"], d, c) for f in fs]],
                ]))
            h = u["horas"]
            aprox = "~" if iso in U.HORAS_APROXIMADAS else ""
            st.markdown(tabela([f"**{L['horas_t']}**", ""], [                  # duas colunas: cabe na tela do celular
                [L["homem"], aprox + num(h[0]) + " h"],
                [L["mulher"], aprox + num(h[1]) + " h"],
                [L["casal"], nd if aprox else num(sum(h)) + " h"],
                [L["valor"], moeda(iso, u["horas_valor"]) if u["horas_valor"] else nd],
            ]))
            st.caption(L["horas_def"][iso])
            calc = moeda(iso, u["por_filho_mes"][0])
            if u["por_filho_mes"][1] != u["por_filho_mes"][0]:
                calc += L["ate"] + moeda(iso, u["por_filho_mes"][1])
            obs = L["conf_obs"][iso].format(v=moeda(iso, u["observado_mes"])) if u["observado_mes"] else nd
            st.markdown(L["conf"].format(calc=calc, obs=obs))
    st.markdown(L["notas"])

    st.subheader(L["idoso"])
    st.markdown(L["idoso_intro"])
    idosos = {iso: _contas(iso)["a"] for iso in U.PAISES}

    def linha(rotulo: str, fn) -> list:
        return [rotulo, *[fn(iso, idosos[iso]) for iso in U.PAISES]]

    def valor(chave: str):
        return lambda iso, a: num(a[chave] / ESCALA_CONTAS[iso][0], ESCALA_CONTAS[iso][1])

    def sos(iso: str, a: dict) -> str:
        s = a["vivem_sos"]
        if not s:
            return nd
        n = f"{num(s['numero'] / 1e6, 2)} {L['mi']}" if s["numero"] >= 1e6 else f"{num(s['numero'] / 1e3, 1)} {L['mil']}"
        partes = [L[s["unidade"]].format(n=n)]
        if s["parte"]:
            partes.append(L["dos"].format(p=num(s["parte"], 1)))
        if s["mulheres"] == "2/3":
            partes.append(L["dois_tercos"])
        elif s["mulheres"]:
            partes.append(L["mulheres"].format(p=num(s["mulheres"])))
        return "; ".join(partes) + f" ({s['ano']})"

    st.markdown(tabela(["", *[nome_pais(iso, idioma) for iso in U.PAISES]], [
        linha(L["perfil"], lambda iso, a: f"{a['ano']} · {L['unid'][iso]}"),
        linha(L["renda"], valor("renda")),
        linha(L["consumo"], valor("consumo")),
        linha(L["falta"], valor("deficit")),
        linha(L["coberto"], lambda iso, a: num(a["coberto"], 1) + "%"),
        linha(L["razao"], lambda iso, a: num(a["deficit_por_renda_adulto"], 2)),
        linha(L["sos"], sos),
        linha(L["cuidado"], lambda iso, a: nd),
    ]))
    st.caption(L["idoso_notas"])
    fontes = [*U.FONTES_CONTAS.values(), FONTE_ISTAT_AJUDA]
    st.caption(L["fontes"] + " · ".join(f"[{nome}]({url})" for nome, url in fontes))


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
