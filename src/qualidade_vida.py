"""
Qualidade de vida por tipo de família e por idade: Itália (Eurostat, 2024), Japão (Comprehensive Survey of Living Conditions, 2024) e
comparação de Itália, Japão, Coreia do Sul e Costa Rica (OCDE). Leitura complementar (não integra o working paper).

Todos os valores são observados e copiados das fontes em FONTES (conferidos em 05/12/2026); aqui só se somam categorias e se calculam
razões. None = não disponível na fonte. Fontes, método e limites em docs/qualidade_vida_fonte.md.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Itália, 2024 (Eurostat, EU-SILC). renda: mediana equivalente disponível, EUR. pobreza: abaixo de 60% da mediana (%).
# superlotacao: %. aperto: dificuldade para fechar o mês, (muita, com dificuldade, alguma) (%). privacao: material e social severa (%).
# ---------------------------------------------------------------------------
ITALIA_ANO = 2024
GRUPOS_ITALIA = {"sem": ("A1_LT65", "A2_2LT65"), "com": ("A2_DCH1", "A2_DCH2", "A2_DCH_GE3", "A1_DCH"),
                 "idosos": ("A1_GE65", "A2_GE1_GE65"), "totais": ("DCH", "NDCH", "TOTAL")}
ITALIA = {  # código Eurostat: (renda, pobreza, superlotacao, aperto, privacao)
    "A1_LT65": (None, 23.3, 10.4, (7.4, 11.8, 35.4), 11.0),
    "A2_2LT65": (26241, 14.4, 9.1, (5.2, 11.5, 28.3), 7.9),
    "A2_DCH1": (21926, 16.6, 19.5, (5.7, 11.8, 32.3), 7.5),
    "A2_DCH2": (19086, 19.3, 33.2, (6.2, 12.5, 40.5), 7.1),
    "A2_DCH_GE3": (15581, 30.7, 55.9, (13.3, 19.7, 39.2), 19.2),
    "A1_DCH": (15247, 33.5, 40.1, (9.4, 19.9, 38.0), 14.2),
    "A1_GE65": (None, 27.0, 2.9, (5.3, 13.8, 38.8), 8.7),
    "A2_GE1_GE65": (21475, 14.9, 5.3, (3.8, 10.2, 33.6), 6.6),
    "DCH": (18969, 21.4, 37.4, (7.2, 14.8, 38.1), 9.4),
    "NDCH": (22163, 16.7, 12.2, (4.7, 11.3, 34.6), 7.7),
    "TOTAL": (20605, 18.9, None, (5.8, 12.9, 36.2), 8.5),
}
REFERENCIA_ITALIA = "A2_2LT65"                      # dois adultos com menos de 65 anos, sem filhos

# ---------------------------------------------------------------------------
# Japão, pesquisa de 2024 (renda de 2023). Valores em dezenas de milhares de ienes (万円) por ano, salvo vida_dificil (%)
# e pessoas (média de pessoas por domicílio, junho de 2024).
# ---------------------------------------------------------------------------
JAPAO_ANO, JAPAO_ANO_RENDA = 2024, 2023
GRUPOS_JAPAO = ("todos", "idosos", "nao_idosos", "criancas")
JAPAO = {
    "todos": dict(pessoas=2.20, vida_dificil=58.9, renda=536.0, disponivel=415.6, por_pessoa=243.6,
                  trabalho=390.6, pensoes=112.5, patrimonio=13.7, beneficios=5.1, auxilio_crianca=2.1, outros=14.1),
    "idosos": dict(pessoas=1.49, vida_dificil=55.8, renda=314.8, disponivel=266.7, por_pessoa=206.7,
                   trabalho=79.7, pensoes=200.0, patrimonio=14.4, beneficios=1.8, auxilio_crianca=0.0, outros=18.9),
    "nao_idosos": dict(pessoas=None, vida_dificil=None, renda=666.7, disponivel=508.7, por_pessoa=256.4,
                       trabalho=574.2, pensoes=60.8, patrimonio=13.3, beneficios=7.0, auxilio_crianca=3.4, outros=11.3),
    "criancas": dict(pessoas=3.93, vida_dificil=64.3, renda=820.5, disponivel=621.5, por_pessoa=204.0,
                     trabalho=761.0, pensoes=23.1, patrimonio=13.1, beneficios=18.0, auxilio_crianca=14.4, outros=5.3),
}

# ---------------------------------------------------------------------------
# OCDE. Os valores foram medidos na posição dos marcadores dos gráficos (vetoriais) dos PDFs; erro aproximado de 0,3 ponto.
# ---------------------------------------------------------------------------
PAISES = ("ITA", "JPN", "KOR", "CRI")
# Superlotação no quinto mais pobre da população, por idade (HC2.1.5): (ano, menores de 18, 18 a 64, 65 ou mais), %.
SUPERLOTACAO = {"ITA": (2024, 45.2, 32.8, 6.1), "JPN": None, "KOR": (2023, 14.7, 7.5, 1.4), "CRI": (2024, 33.9, 22.0, 5.2),
                "OCDE": (None, 31.6, 23.9, 9.4)}
# Pobreza relativa, abaixo de 50% da mediana (CO2.2.A): (ano, crianças de 0 a 17, população total), %.
POBREZA = {"ITA": (2021, 15.7, 12.8), "JPN": (2021, 11.5, 15.5), "KOR": (2022, 9.6, 15.0), "CRI": (2023, 29.7, 21.1),
           "OCDE": (None, 12.3, 11.3)}

FONTES = {  # (nome em português, nome em inglês, endereço)
    "eurostat_renda": ("Eurostat, ilc_di04 (renda por tipo de domicílio)", "Eurostat, ilc_di04 (income by household type)",
                       "https://ec.europa.eu/eurostat/databrowser/view/ilc_di04/default/table"),
    "eurostat_pobreza": ("Eurostat, ilc_li03 (risco de pobreza)", "Eurostat, ilc_li03 (risk of poverty)",
                         "https://ec.europa.eu/eurostat/databrowser/view/ilc_li03/default/table"),
    "eurostat_superlotacao": ("Eurostat, ilc_lvho05b (superlotação)", "Eurostat, ilc_lvho05b (overcrowding)",
                              "https://ec.europa.eu/eurostat/databrowser/view/ilc_lvho05b/default/table"),
    "eurostat_aperto": ("Eurostat, ilc_mdes09 (dificuldade para fechar o mês)", "Eurostat, ilc_mdes09 (inability to make ends meet)",
                        "https://ec.europa.eu/eurostat/databrowser/view/ilc_mdes09/default/table"),
    "eurostat_privacao": ("Eurostat, ilc_mdsd02 (privação material e social severa)", "Eurostat, ilc_mdsd02 (severe material and social deprivation)",
                          "https://ec.europa.eu/eurostat/databrowser/view/ilc_mdsd02/default/table"),
    "japao": ("MHLW, 2024年国民生活基礎調査の概況", "MHLW, 2024年国民生活基礎調査の概況",
              "https://www.mhlw.go.jp/toukei/saikin/hw/k-tyosa/k-tyosa24/dl/10.pdf"),
    "ocde_moradia": ("OCDE, Affordable Housing Database, HC2.1 (02/10/2025)", "OECD Affordable Housing Database, HC2.1 (2 Oct 2025)",
                     "https://webfs.oecd.org/Els-com/Affordable_Housing_Database/HC2-1-Living-space.pdf"),
    "ocde_pobreza": ("OCDE, Family Database, CO2.2 (novembro de 2024)", "OECD Family Database, CO2.2 (November 2024)",
                     "https://webfs.oecd.org/els-com/Family_Database/CO_2_2_Child_Poverty.pdf"),
}


def italia(codigo: str) -> dict:
    """Um tipo de domicílio italiano; aperto = soma das três categorias de dificuldade."""
    renda, pobreza, superlotacao, aperto, privacao = ITALIA[codigo]
    ref = ITALIA[REFERENCIA_ITALIA][0]
    return dict(renda=renda, renda_vs_referencia=None if renda is None else 100 * (renda / ref - 1), pobreza=pobreza,
                superlotacao=superlotacao, aperto=round(sum(aperto), 1), privacao=privacao)


def japao(grupo: str) -> dict:
    """Um grupo de domicílios japonês, com o dinheiro público (pensões públicas + outros benefícios sociais) e sua parte na renda."""
    d = dict(JAPAO[grupo])
    d["publico"] = round(d["pensoes"] + d["beneficios"], 1)
    d["parte_publica"] = 100 * d["publico"] / d["renda"]
    return d


def razao_dinheiro_publico() -> float:
    """Dinheiro público por domicílio: domicílios de idosos ÷ domicílios com crianças (Japão)."""
    return japao("idosos")["publico"] / japao("criancas")["publico"]
