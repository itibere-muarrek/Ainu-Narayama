"""IVAT v3 (Compêndio Simplificado do autor, 21/12/2026): VP/SI de cada indústria, Δ e a razão de imputação.

  VP/SI   = valor da produção (com subsídios, impostos sobre produtos e encargos do governo, como no desenho) ÷ salários
  Δ       = (VP/SI)_referência − (VP/SI)_comparado
  imputação = (VP/SI)_referência ÷ (VP/SI)_comparado − 1   (decisão do autor, 21/12/2026)
  Cd      = (1 + juro da referência) ÷ (1 + juro do comparado), por perfil de empresa (PME, grande) e país (autor, 21/12/2026:
            os juros são por perfil de crédito); OCDE, Financing SMEs and Entrepreneurs Scoreboard, 2024
  Tc      = em separado; sem dado nesta versão (n/d)
Sinal: positivo, a referência gera mais valor por salário; negativo, gera menos.

Externo: calçados e vestuário do Brasil × China, Itália e EUA (data/ivat/processed/planilhas/ivat_BRA_G2_vp_completo.csv).
Interno: o mesmo setor por estado (IBGE, PIA 2024, tabela 10457; VP = valor bruto da produção industrial + encargos;
SI = salários, retiradas e outras remunerações), uma aba por estado de referência.
Uso: python scripts/ivat/ivat_v3_planilha.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
PL = RAIZ / "data/ivat/processed/planilhas"
PIA = RAIZ / "data/territorial/bra/raw/pia_10457_cnae13_15_2024.json"
JUROS = RAIZ / "data/ivat/raw/juros_porte_oecd.csv"
ANO_JUROS = 2024
# equalização (Compêndio Simplificado v5 e autor, 21/12/2026): alíquota = max(0, 1 − Índice de Paridade) sobre as importações vindas
# de cada concorrente; o valor arrecadado é deduzido das obrigações das empresas internas; recalculado todo ano
LISTA = RAIZ / "data/ivat/raw/fornecedores_lista.csv"
CAMBIO_2024 = 5.3895          # R$/US$, média de 2024 (Banco Central, SGS 3698, venda, média mensal)
ENCARGOS_PIA_2024 = 11549.637  # R$ milhões, encargos sociais e trabalhistas do setor (PIA 2024, tabela 10457, variável 834)
OBRIGACOES_TRU_2021 = 49597 + 1753 + 7857  # R$ milhões: impostos sobre produtos (parte nacional) + outros líquidos + contribuições
CODIGO = {"Brasil": "BRA", "China": "CHN", "Itália": "ITA", "Estados Unidos": "USA"}
# medida uniforme (autor, 21/12/2026): VP/SI = produção ÷ salários, mesma fonte para todos (UNIDO INDSTAT 2026, ISIC 13+14+15);
# China por publicações independentes (2024): receita e emprego (NBS) e salário efetivamente pago (Public Eye, ponto médio)
UNIDO = RAIZ / "data/ivat/raw/unido_indstat4_g2.csv"
CHINA = RAIZ / "data/ivat/raw/china_g2_2024.csv"
NOME = {"BRA": "Brasil", "CHN": "China", "ITA": "Itália", "USA": "Estados Unidos", "IND": "Índia", "BGD": "Bangladesh",
        "IDN": "Indonésia", "TUR": "Turquia", "PER": "Peru", "VNM": "Vietnã", "ARG": "Argentina", "NGA": "Nigéria"}
SIGLA = {"Rondônia": "RO", "Acre": "AC", "Amazonas": "AM", "Roraima": "RR", "Pará": "PA", "Amapá": "AP", "Tocantins": "TO",
         "Maranhão": "MA", "Piauí": "PI", "Ceará": "CE", "Rio Grande do Norte": "RN", "Paraíba": "PB", "Pernambuco": "PE",
         "Alagoas": "AL", "Sergipe": "SE", "Bahia": "BA", "Minas Gerais": "MG", "Espírito Santo": "ES", "Rio de Janeiro": "RJ",
         "São Paulo": "SP", "Paraná": "PR", "Santa Catarina": "SC", "Rio Grande do Sul": "RS", "Mato Grosso do Sul": "MS",
         "Mato Grosso": "MT", "Goiás": "GO", "Distrito Federal": "DF", "Brasil": "BR"}
COLUNAS = {"unidade": "Indústria", "ano": "Ano", "moeda": "Moeda", "VP": "VP (valor da produção + subsídios + impostos e encargos)",
           "SI": "SI (salários)", "VP_SI": "VP/SI", "delta": "Δ = (VP/SI) ref. − comparado",
           "imputacao": "Imputação = (VP/SI) ref. ÷ comparado − 1", "Tc": "Tc",
           "Cd_PME": "Cd, PME × PME", "Cd_grande": "Cd, grande × grande", "Cd": "Cd", "fonte": "Fonte"}


def comparar(d: pd.DataFrame, ref: str) -> pd.DataFrame:
    r = d.loc[ref, "VP_SI"]
    a = d.copy()
    a["delta"] = r - a.VP_SI
    a["imputacao"] = r / a.VP_SI - 1
    a["Tc"] = np.nan
    a["Cd"] = np.nan
    outros = a.drop(index=ref)
    if "pessoal" in a:
        outros = outros.sort_values("pessoal", ascending=False)
        if ref != "Brasil":
            outros = pd.concat([outros.loc[["Brasil"]], outros.drop(index="Brasil")])
    return pd.concat([a.loc[[ref]], outros]).reset_index(names="unidade")


def juros() -> pd.DataFrame:
    j = pd.read_csv(JUROS)
    return j[j.ano == ANO_JUROS].pivot_table(index="codigo", columns="porte", values="juro_pct_aa") / 100


def cd_porte() -> pd.DataFrame:
    """Cd de cada perfil brasileiro (referência) diante de cada perfil de cada país."""
    j = juros()
    linhas = []
    for nome, c in CODIGO.items():
        for pc in ("PME", "grande"):
            l = {"comparado": f"{nome}, {pc}", "juro_comparado": j.loc[c, pc]}
            for pr in ("PME", "grande"):
                l[f"Cd_BRA_{pr}"] = (1 + j.loc["BRA", pr]) / (1 + j.loc[c, pc])
            linhas.append(l)
    return pd.DataFrame(linhas)


def equalizacao(x: pd.DataFrame) -> pd.DataFrame:
    l = pd.read_csv(LISTA)
    l = l[l.pais == "BRA"]
    inv = {v: k for k, v in NOME.items()}
    ip = {inv[u]: v + 1 for u, v in zip(x.unidade, x.imputacao) if u != "Brasil"}
    e = pd.DataFrame({"concorrente": l.parceiro, "importacoes_musd": l.imgr_musd, "parte": l.parte})
    e["indice_paridade"] = e.concorrente.map(ip)
    e["aliquota"] = (1 - e.indice_paridade).clip(lower=0)
    e["arrecadacao_musd"] = e.aliquota * e.importacoes_musd
    e["arrecadacao_rmi"] = e.arrecadacao_musd * CAMBIO_2024
    tot = {"concorrente": "Total", "importacoes_musd": e.importacoes_musd.sum(), "parte": e.parte.sum(),
           "arrecadacao_musd": e.arrecadacao_musd.sum(), "arrecadacao_rmi": e.arrecadacao_rmi.sum()}
    tot["reducao_encargos"] = tot["arrecadacao_rmi"] / ENCARGOS_PIA_2024
    tot["reducao_obrigacoes"] = tot["arrecadacao_rmi"] / OBRIGACOES_TRU_2021
    return pd.concat([e, pd.DataFrame([tot])], ignore_index=True)


def externo_uniforme() -> pd.DataFrame:
    u = pd.read_csv(UNIDO).set_index("codigo")
    u = u[u.index.isin(["BRA", "CHN", "ITA", "USA", "IND", "BGD", "IDN", "TUR", "PER"])]   # Brasil e seus concorrentes com dado
    d = pd.DataFrame({"ano": u.ano, "moeda": "moeda local", "VP": u.producao_moeda_local, "SI": u.salarios_moeda_local,
                      "fonte": ["UNIDO INDSTAT 2026 (ISIC 13+14+15)" if f.startswith("UNIDO") else f for f in u.fonte]})
    c = pd.read_csv(CHINA).set_index("item").valor
    vp = (c.receita_textil_17 + c.receita_vestuario_18 + c.receita_couro_calcados_19) * 1e9
    emp = (c.emprego_textil_17 + c.emprego_vestuario_18 + c.emprego_couro_calcados_19) * 1e6
    w = (c.salario_independente_min + c.salario_independente_max) / 2
    d.loc["CHN"] = [2024, "yuan", vp, emp * w, "NBS (receita e emprego 2024); salário: Public Eye 2024 (ponto médio de 6.000–10.000 yuan/mês efetivamente pagos)"]
    d["VP_SI"] = d.VP / d.SI
    d.index = [NOME[i] for i in d.index]
    x = comparar(d, "Brasil")
    j = juros()
    inv = {v: k for k, v in NOME.items()}
    for pc in ("PME", "grande"):
        x[f"Cd_{pc}"] = [(1 + j.loc["BRA", pc]) / (1 + j.loc[inv[u], pc]) if inv[u] in j.index else np.nan for u in x.unidade]
    return x.drop(columns="Cd")


def externo() -> pd.DataFrame:
    v = pd.read_csv(PL / "ivat_BRA_G2_vp_completo.csv").set_index("país")
    d = pd.DataFrame({"ano": v.fonte.str[:4].astype(int), "moeda": v.moeda, "VP": v.vp, "SI": v.sp,
                      "fonte": v.fonte.str.split(", ", n=1).str[1]})
    d["VP_SI"] = d.VP / d.SI
    x = comparar(d, "Brasil")
    j = juros()
    for pc in ("PME", "grande"):
        x[f"Cd_{pc}"] = [(1 + j.loc["BRA", pc]) / (1 + j.loc[CODIGO[u], pc]) for u in x.unidade]
    return x.drop(columns="Cd")


def estados() -> pd.DataFrame:
    r = json.loads(PIA.read_text(encoding="utf-8"))
    k = {v: c for c, v in r[0].items()}
    x = pd.DataFrame([{"uf": i[k["Unidade da Federação"]], "var": i[k["Variável (Código)"]], "v": i["V"]} for i in r[1:]])
    x["v"] = pd.to_numeric(x.v, errors="coerce")
    p = x.pivot_table(index="uf", columns="var", values="v", aggfunc="sum")
    p.loc["Brasil"] = p.sum()
    d = pd.DataFrame({"ano": 2024, "moeda": "R$ mil", "VP": p["810"] + p["834"], "SI": p["673"], "pessoal": p["631"],
                      "fonte": "IBGE, PIA 2024 (tabela 10457)"})
    d["VP_SI"] = d.VP / d.SI
    return d


NOTAS = [
    ("IVAT v3", "Compêndio do IVAT, Versão Simplificada v3 (autor, 21/12/2026): VP/SI de cada indústria, Δ, imputação; Tc e Cd em separado; automação interna"),
    ("VP/SI", "valor da produção (com subsídios, impostos sobre produtos e encargos do governo) ÷ salários"),
    ("Δ", "(VP/SI) da referência − (VP/SI) do comparado"),
    ("Imputação", "(VP/SI) da referência ÷ (VP/SI) do comparado − 1; positivo, a referência gera mais valor por salário; negativo, gera menos"),
    ("Cd", f"(1 + juro da referência) ÷ (1 + juro do comparado), por perfil de empresa: PME e grande (autor: os juros são por perfil de crédito). Juro efetivo dos empréstimos, % ao ano, {ANO_JUROS}, OCDE, Financing SMEs and Entrepreneurs Scoreboard (mesmo método em 46 países). Aba 'Cd por porte': cada perfil brasileiro diante de cada perfil de cada país. Nas abas por estado, Cd n/d (sem juro por estado)"),
    ("Tc", "n/d nesta versão (tarifas ainda não coletadas)"),
    ("Equalização", f"Compêndio Simplificado v5 e autor (21/12/2026): Índice de Paridade = (VP/SI) Brasil ÷ (VP/SI) concorrente; alíquota = max(0, 1 − Índice) sobre as importações do setor vindas de cada concorrente (OCDE TiVA, 2024, US$); arrecadação em R$ ao câmbio médio de 2024 ({CAMBIO_2024}, Banco Central SGS 3698). O valor arrecadado é deduzido das obrigações das empresas internas; recalculado todo ano, porque os concorrentes mudam seus custos. Redução sobre os encargos sociais e trabalhistas do setor (PIA 2024) e sobre as obrigações totais (impostos + contribuições, TRU 2021). Concorrente sem VP/SI: n/d"),
    ("Externo BRA", "medida uniforme (autor, 21/12/2026): VP/SI = produção ÷ salários, UNIDO INDSTAT 2026 (ISIC Rev. 4, divisões 13+14+15), último ano com os dois dados de cada país; Itália 2024: Eurostat, SBS; China 2024 por publicações independentes: receita e emprego das empresas acima do porte mínimo (NBS via Zhiyan) e salário efetivamente pago (Public Eye 2024, entrevistas de 2023: 6.000–10.000 yuan/mês com horas extras; ponto médio 96.000 yuan/ano). Referências oficiais da China em data/ivat/raw/china_g2_2024.csv (NBS 2024: operários da indústria 76.940; privadas 71.467 yuan/ano). Vietnã (sem produção desde 2012), Argentina e Nigéria: n/d"),
    ("Externo BRA contas nacionais", "calçados e vestuário (ISIC C13T15): Brasil (IBGE TRU 2021), China (NBS 2020), Itália (Eurostat 2021), EUA (OCDE 2021); cada país na sua moeda (a razão dispensa o câmbio); China: SI = remuneração × (1 − τ efetivo)"),
    ("Interno", "CNAE 13, 14 e 15 por estado, IBGE, PIA 2024 (empresas com 5 ou mais pessoas ocupadas): VP = valor bruto da produção industrial + encargos sociais e trabalhistas; SI = salários, retiradas e outras remunerações; uma aba por estado de referência"),
    ("Aplicação", "referência para a comparação CNPJ × CNPJ"),
]
FMT = {"Cd_PME": "0.000", "Cd_grande": "0.000", "juro_comparado": "0.00%", "Cd_BRA_PME": "0.000", "Cd_BRA_grande": "0.000", "VP": "#,##0", "SI": "#,##0", "VP_SI": "0.00", "delta": "0.00", "imputacao": "0.0%", "pessoal": "#,##0"}


def escrever(w, nome: str, t: pd.DataFrame) -> None:
    cols = [c for c in COLUNAS if c in t] + (["pessoal"] if "pessoal" in t else [])
    t = t[cols].rename(columns={**COLUNAS, "pessoal": "Pessoas ocupadas"})
    t.to_excel(w, sheet_name=nome, index=False)
    ws = w.sheets[nome]
    for j, c in enumerate(cols, start=1):
        L = ws.cell(1, j).column_letter
        ws.column_dimensions[L].width = 24 if c in ("unidade", "fonte") else 16
        if c in FMT:
            for i in range(2, ws.max_row + 1):
                ws.cell(i, j).number_format = FMT[c]
    ws.freeze_panes = "B2"


def main() -> Path:
    arq = PL / "IVAT_v3_G2_vestuario.xlsx"
    e = estados()
    ordem = ["Brasil"] + list(e.drop(index="Brasil").sort_values("pessoal", ascending=False).index)
    with pd.ExcelWriter(arq, engine="openpyxl") as w:
        pd.DataFrame(NOTAS, columns=["Item", "Descrição"]).to_excel(w, sheet_name="Notas", index=False)
        w.sheets["Notas"].column_dimensions["A"].width = 16
        w.sheets["Notas"].column_dimensions["B"].width = 140
        x = externo_uniforme()
        escrever(w, "Externo BRA", x)
        x.to_csv(PL / "ivat_v3_BRA_G2_externo.csv", index=False, lineterminator="\n")
        xn = externo()
        escrever(w, "Externo BRA contas nacionais", xn)
        xn.to_csv(PL / "ivat_v3_BRA_G2_externo_contas_nacionais.csv", index=False, lineterminator="\n")
        eq = equalizacao(x)
        eq.to_csv(PL / "ivat_v5_BRA_G2_equalizacao.csv", index=False, lineterminator="\n")
        nomes = {"concorrente": "Concorrente", "importacoes_musd": "Importações do setor, 2024 (US$ mi)", "parte": "Parte nas importações",
                 "indice_paridade": "Índice de Paridade", "aliquota": "Alíquota = max(0, 1 − Índice)", "arrecadacao_musd": "Arrecadação (US$ mi)",
                 "arrecadacao_rmi": "Arrecadação (R$ mi)", "reducao_encargos": "Redução possível: % dos encargos do setor (PIA 2024)",
                 "reducao_obrigacoes": "Redução possível: % das obrigações totais do setor (TRU 2021)"}
        eq.rename(columns=nomes).to_excel(w, sheet_name="Equalização", index=False)
        ws = w.sheets["Equalização"]
        fm = {"importacoes_musd": "#,##0.0", "parte": "0.0%", "indice_paridade": "0.000", "aliquota": "0.0%", "arrecadacao_musd": "#,##0.0",
              "arrecadacao_rmi": "#,##0.0", "reducao_encargos": "0.0%", "reducao_obrigacoes": "0.0%"}
        for j_, c in enumerate(eq.columns, start=1):
            ws.column_dimensions[ws.cell(1, j_).column_letter].width = 20
            if c in fm:
                for i in range(2, ws.max_row + 1): ws.cell(i, j_).number_format = fm[c]
        cp = cd_porte()
        cp.to_csv(PL / "ivat_v3_BRA_cd_porte.csv", index=False, lineterminator="\n")
        cp.rename(columns={"comparado": "Comparado (país, perfil)", "juro_comparado": f"Juro do comparado ({ANO_JUROS})",
                           "Cd_BRA_PME": "Cd: PME brasileira ÷ comparado", "Cd_BRA_grande": "Cd: grande brasileira ÷ comparado"}).to_excel(w, sheet_name="Cd por porte", index=False)
        ws = w.sheets["Cd por porte"]
        for j_, f in ((1, None), (2, "0.00%"), (3, "0.000"), (4, "0.000")):
            ws.column_dimensions[ws.cell(1, j_).column_letter].width = 28
            if f:
                for i in range(2, ws.max_row + 1): ws.cell(i, j_).number_format = f
        for ref in ordem:
            escrever(w, f"Interno {SIGLA[ref]}", comparar(e, ref))
    return arq


if __name__ == "__main__":
    print(main())
