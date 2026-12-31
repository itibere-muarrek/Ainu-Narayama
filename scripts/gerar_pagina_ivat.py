"""
Gera a página pública do IVAT no ainu.systems (PT/EN) a partir do registro das camadas 1–3 (data/ivat/registro/).

Texto e fórmulas: Compêndio do IVAT, Versão Simplificada v5 e v9 (autor, 21/12/2026). Números: registro VP/SI (camada 1),
paridade e equalização (camada 2) e saída territorial do Brasil (camada 3). A página copia os três CSV para a pasta dela.

Saídas:
  landing/ainu-systems/ivat/index.html
  landing/ainu-systems/ivat/{vp_si.csv, paridade.csv, paridade_resumo.csv, saida_territorial_BRA_G2.csv}
  landing/ainu-systems/sitemap.xml (acrescenta a página, se ainda não estiver)

Rodar da raiz do repositório:  python scripts/gerar_pagina_ivat.py
"""

from __future__ import annotations

import html
import importlib.util
import json
import shutil
import sys
import unicodedata
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.i18n import nome_pais  # noqa: E402

REG = RAIZ / "data" / "ivat" / "registro"
PAGINA = RAIZ / "landing" / "ainu-systems" / "ivat"
ARQS = ["vp_si.csv", "paridade.csv", "paridade_resumo.csv", "saida_territorial_BRA_G2.csv"]
REFERENCIAS = ["BRA", "ITA", "JPN", "KOR", "CRI", "MAR", "CHN", "VNM", "CHL",
               "SAU", "MEX", "IDN", "IND", "AUS", "USA", "RUS", "GBR", "SWE", "FRA", "DEU"]   # liberados pelo autor: MAR, CHN e VNM em 24/12/2026; CHL em 25/12/2026; os onze da segunda linha em 31/12/2026
N_POLOS = 20

_spec = importlib.util.spec_from_file_location("perfis", RAIZ / "scripts" / "gerar_perfis_nta.py")
_perfis = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_perfis)
CSS = _perfis.CSS + """
    .f { font-family:var(--f-mono); font-size:.9rem; background:var(--white); border:1px solid var(--divider); border-radius:6px; padding:.7rem 1rem; color:var(--ink); }
    td.n, th.n { text-align:right; white-space:nowrap; }
    .nd { color:var(--glow); }
"""

NOMES = {
    "pt": {"ESP": "Espanha", "PAK": "Paquistão", "TUN": "Tunísia", "ROU": "Romênia", "BGD": "Bangladesh", "KHM": "Camboja",
           "TWN": "Taiwan", "E_O": "Demais da Europa (agregado da OCDE)", "COL": "Colômbia", "CZE": "Tchéquia", "AUT": "Áustria",
           "BEL": "Bélgica", "BGR": "Bulgária", "CHE": "Suíça", "MMR": "Mianmar", "NLD": "Países Baixos", "PER": "Peru",
           "PRT": "Portugal", "TUR": "Turquia", "MYS": "Malásia", "MAR": "Marrocos", "DNK": "Dinamarca", "EST": "Estônia", "FIN": "Finlândia", "NOR": "Noruega", "HKG": "Hong Kong", "JOR": "Jordânia"},
    "en": {"ESP": "Spain", "PAK": "Pakistan", "TUN": "Tunisia", "ROU": "Romania", "BGD": "Bangladesh", "KHM": "Cambodia",
           "TWN": "Taiwan", "E_O": "Rest of Europe (OECD aggregate)", "COL": "Colombia", "CZE": "Czechia", "AUT": "Austria",
           "BEL": "Belgium", "BGR": "Bulgaria", "CHE": "Switzerland", "MMR": "Myanmar", "NLD": "Netherlands", "PER": "Peru",
           "PRT": "Portugal", "TUR": "Türkiye", "MYS": "Malaysia", "MAR": "Morocco", "DNK": "Denmark", "EST": "Estonia", "FIN": "Finland", "NOR": "Norway", "HKG": "Hong Kong", "JOR": "Jordan"},
}


def nome(iso: str, lang: str) -> str:
    n = nome_pais(iso, lang)
    return NOMES[lang].get(iso, n) if n == iso else n


def num(x, lang: str, nd: int = 2, pct: bool = False) -> str:
    if x is None or pd.isna(x):
        return '<span class="nd">n/d</span>'
    v = x * 100 if pct else x
    s = f"{v:,.{nd}f}"
    if lang == "pt":
        s = s.replace(",", "§").replace(".", ",").replace("§", ".")
    return s + ("%" if pct else "")


def tabela(cab: list[str], linhas: list[list[str]], num_cols: set[int]) -> str:
    h = "".join(f'<th class="n">{c}</th>' if i in num_cols else f"<th>{c}</th>" for i, c in enumerate(cab))
    b = "".join("<tr>" + "".join(f'<td class="n">{v}</td>' if i in num_cols else f"<td>{v}</td>" for i, v in enumerate(l)) + "</tr>"
                for l in linhas)
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


T = {
    "pt": {
        "titulo": "IVAT · Paridade setorial: calçados e vestuário | AINU.Systems",
        "desc": "IVAT: razão VP/SI, índice de paridade setorial, alíquota de equalização e saída territorial do setor de calçados e vestuário (Brasil, Itália, Japão, Coreia do Sul, Costa Rica, Marrocos, China, Vietnã, Chile, Arábia Saudita, México, Indonésia, Índia, Austrália, Estados Unidos, Rússia, Reino Unido, Suécia, França e Alemanha).",
        "eyebrow": "IVAT · Calçados e vestuário (ISIC 13–15)",
        "h1": "IVAT: paridade setorial em calçados e vestuário",
        "lead": "O IVAT mede assimetrias setoriais de valorização do trabalho humano para devolver isonomia competitiva às cidades do interior, do campo e às pequenas e médias empresas. É o equilibrador do corpo da sustentabilidade geracional e da glocalização. A automação é imputada apenas indústria por indústria.",
        "esc": "Escalas. O IVAT opera setor por setor (país × país). A automação é imputada indústria por indústria (CNPJ × CNPJ). Países iniciais: Brasil, Itália, Japão, Coreia do Sul e Costa Rica. Países incluídos em 24/12/2026: Marrocos, China e Vietnã. País incluído em 25/12/2026: Chile. Países incluídos em 31/12/2026: Arábia Saudita, México, Indonésia, Índia, Austrália, Estados Unidos, Rússia, Reino Unido, Suécia, França e Alemanha. Setor piloto: calçados e vestuário.",
        "down": "Dados", "d1": "VP/SI por país (CSV)", "d2": "Paridade por concorrente (CSV)", "d3": "Resumo por país (CSV)", "d4": "Polos do Brasil (CSV)",
        "a_h": "A. Fórmulas",
        "a_f": "VP/SI = valor da produção ÷ salários pagos<br>Índice de Paridade = (VP/SI)<sub>referência</sub> ÷ (VP/SI)<sub>concorrente</sub><br>Imputação = Índice de Paridade − 1<br>Alíquota / Redução = max(0, 1 − Índice de Paridade)",
        "a_p": "<strong>Face externa:</strong> taxação compensatória sobre o setor do país que está em vantagem, na medida da distância de valorização do trabalho. <strong>Face interna:</strong> a mesma distância retira impostos do setor em desvantagem dentro do país. <strong>Base e destino:</strong> a alíquota incide sobre as importações vindas de cada concorrente, pagas pelo importador; o valor arrecadado é deduzido das obrigações das empresas internas, em pequenas reduções ao longo do tempo. <strong>Acolchoado:</strong> cada equalização reduz a distância residual; o cálculo é refeito todo ano.",
        "b_h": "B. Registro de VP e SI (camada 1)", "b_p": "Uma linha por país: ano, VP/SI, situação (realizado / n/d) e fonte. Medida uniforme: UNIDO INDSTAT (produção ÷ salários); onde a fonte está defasada, fonte nacional ou publicação independente.",
        "b_cab": ["País", "Papel", "Ano", "VP/SI", "Situação", "Fonte", "Nota"],
        "papel": {"referência": "referência", "concorrente": "concorrente", "referência e concorrente": "referência e concorrente"},
        "c_h": "C. Paridade e equalização (camada 2)", "c_p": "Para cada país de referência, os exportadores que cobrem as importações do setor (OCDE TiVA, 2024). Arrecadação = alíquota × importações vindas do concorrente.",
        "c_cab": ["País de referência", "VP/SI", "Concorrentes (com dado)", "Importações cobertas", "Arrecadação (US$ mi)"],
        "c_det": "Por concorrente", "c_cab2": ["Concorrente", "Parte nas importações", "VP/SI", "Índice de Paridade", "Alíquota", "Arrecadação (US$ mi)"],
        "c_brl": "Brasil: R$ {v} milhões ao câmbio médio de 2024 (R$ 5,39 por dólar, Banco Central).",
        "d_h": "D. Saída territorial: polos do Brasil (camada 3)", "d_p": "Regiões imediatas do IBGE com quociente locacional do setor ≥ 1,2. Equalização potencial da região = arrecadação nacional × parte da região no emprego do setor (IBGE, CEMPRE 2024, CNAE 14 e 15). Parte das pequenas e médias empresas da localidade: n/d. Abaixo, os {n} maiores; todos os {t} polos no CSV.",
        "d_cab": ["Região imediata", "Principais municípios do setor", "QL", "Emprego no setor", "Equalização potencial (R$ mi/ano)"],
        "e_h": "E. Fontes",
        "e_li": [
            "UNIDO, INDSTAT 2026 (ISIC Rev. 4, divisões 13, 14 e 15), <a href='https://stat.unido.org/' target='_blank' rel='noopener'>stat.unido.org</a>.",
            "Itália, França, Alemanha, Espanha, Suécia, Portugal, Áustria, Bélgica, Tchéquia, Romênia, Dinamarca e Estônia 2024: Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15). Coreia do Sul 2024: KOSIS, Mining and Manufacturing Survey (KSIC 13+14+15).",
            "China 2024: receita e emprego das empresas acima do porte mínimo (NBS); salário efetivamente pago (Public Eye, 2024).",
            "Japão 2024: METI, 経済構造実態調査 2025, 産業別統計表 (e-Stat). Costa Rica 2022: BCCR, matriz insumo-produto (CEPAL, repositório COU-MIP). Vietnã 2024: produção OCDE TiVA e salários NSO, Anuário Estatístico 2025.",
            "Marrocos 2024: HCP, contas nacionais base 2014, quadro de recursos e empregos (ramo CB0). Taiwan 2024: MOEA, censo de operação das fábricas, tabela 6-1 (receita operacional e salários). Nigéria 2012: NBS, relatório do setor manufatureiro 2010–2012 (setor formal). Argentina 2023: INDEC, quadro de oferta e utilização (produção; salários n/d).",
            "Chile 2024: INE, Encuesta Nacional Industrial Anual (ENIA) 2024, quadros 14 e 17. Tailândia 2021: NSO, censo de negócios e indústria de 2022, tabelas B e C.",
            "Índia 2024: MoSPI, Annual Survey of Industries 2024-25, Volume I, tabelas 2b e 4a. Estados Unidos 2022: Census Bureau, Censo Econômico de 2022, tabela EC2231BASIC (NAICS 313 a 316). Indonésia 2024: BPS, Statistik Industri Manufaktur Indonesia 2024, tabelas 4.3.1 e 4.6.1.",
            "Importações bilaterais: OCDE TiVA (2024). Emprego por região: IBGE, CEMPRE 2024. Câmbio: Banco Central do Brasil (SGS 3698).",
            "Cada linha dos CSV traz a fonte, a data e a nota de definição. UNIDO: ISIC Rev. 4, divisões 13+14+15, consultas de 21 e 23/12/2026.",
        ],
        "rodape": "Itiberê L. G. C. Muarrek · AINU.Systems Research · Registro de {d}.",
        "nav": "Perfis NTA",
    },
    "en": {
        "titulo": "IVAT · Sector parity: footwear and apparel | AINU.Systems",
        "desc": "IVAT: VP/SI ratio, sector parity index, equalization rate and territorial output for footwear and apparel (Brazil, Italy, Japan, South Korea, Costa Rica, Morocco, China, Vietnam, Chile, Saudi Arabia, Mexico, Indonesia, India, Australia, United States, Russia, United Kingdom, Sweden, France and Germany).",
        "eyebrow": "IVAT · Footwear and apparel (ISIC 13–15)",
        "h1": "IVAT: sector parity in footwear and apparel",
        "lead": "The IVAT measures sector asymmetries in how human labour is valued, to restore competitive isonomy to inland and rural towns and to small and medium-sized firms. It is the balancer of the body of generational sustainability and glocalization. Automation is imputed only firm by firm.",
        "esc": "Scales. The IVAT works sector by sector (country × country). Automation is imputed firm by firm. Initial countries: Brazil, Italy, Japan, South Korea and Costa Rica. Countries added on 24 Dec 2026: Morocco, China and Vietnam. Country added on 25 Dec 2026: Chile. Countries added on 31 Dec 2026: Saudi Arabia, Mexico, Indonesia, India, Australia, United States, Russia, United Kingdom, Sweden, France and Germany. Pilot sector: footwear and apparel.",
        "down": "Data", "d1": "VP/SI by country (CSV)", "d2": "Parity by competitor (CSV)", "d3": "Summary by country (CSV)", "d4": "Brazil's hubs (CSV)",
        "a_h": "A. Formulas",
        "a_f": "VP/SI = value of production ÷ wages paid<br>Parity Index = (VP/SI)<sub>reference</sub> ÷ (VP/SI)<sub>competitor</sub><br>Imputation = Parity Index − 1<br>Rate / Reduction = max(0, 1 − Parity Index)",
        "a_p": "<strong>External side:</strong> a compensatory levy on the sector of the country that holds the advantage, in proportion to the gap in how labour is valued. <strong>Internal side:</strong> the same gap removes taxes from the disadvantaged sector within the country. <strong>Base and destination:</strong> the rate applies to imports from each competitor, paid by the importer; the amount collected is deducted from domestic firms' obligations, in small reductions over time. <strong>Cushion:</strong> each equalization reduces the remaining gap; the calculation is redone every year.",
        "b_h": "B. VP and SI register (layer 1)", "b_p": "One row per country: year, VP/SI, status (realized / n/a) and source. Uniform measure: UNIDO INDSTAT (output ÷ wages); where that source lags, national source or independent publication.",
        "b_cab": ["Country", "Role", "Year", "VP/SI", "Status", "Source", "Note"],
        "papel": {"referência": "reference", "concorrente": "competitor", "referência e concorrente": "reference and competitor"},
        "c_h": "C. Parity and equalization (layer 2)", "c_p": "For each reference country, the exporters that cover the sector's imports (OECD TiVA, 2024). Collection = rate × imports from the competitor.",
        "c_cab": ["Reference country", "VP/SI", "Competitors (with data)", "Imports covered", "Collection (US$ m)"],
        "c_det": "By competitor", "c_cab2": ["Competitor", "Share of imports", "VP/SI", "Parity Index", "Rate", "Collection (US$ m)"],
        "c_brl": "Brazil: R$ {v} million at the 2024 average rate (R$ 5.39 per dollar, Central Bank of Brazil).",
        "d_h": "D. Territorial output: Brazil's hubs (layer 3)", "d_p": "IBGE immediate regions with a sector location quotient ≥ 1.2. Potential equalization of a region = national collection × the region's share of sector employment (IBGE, CEMPRE 2024, CNAE 14 and 15). Share of local small and medium firms: n/a. Below, the {n} largest; all {t} hubs in the CSV.",
        "d_cab": ["Immediate region", "Main municipalities in the sector", "LQ", "Sector employment", "Potential equalization (R$ m/year)"],
        "e_h": "E. Sources",
        "e_li": [
            "UNIDO, INDSTAT 2026 (ISIC Rev. 4, divisions 13, 14 and 15), <a href='https://stat.unido.org/' target='_blank' rel='noopener'>stat.unido.org</a>.",
            "Italy, France, Germany, Spain, Sweden, Portugal, Austria, Belgium, Czechia, Romania, Denmark and Estonia 2024: Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15). South Korea 2024: KOSIS, Mining and Manufacturing Survey (KSIC 13+14+15).",
            "China 2024: revenue and employment of enterprises above designated size (NBS); wage actually paid (Public Eye, 2024).",
            "Japan 2024: METI, Economic Structure Survey 2025, tables by industry (e-Stat). Costa Rica 2022: BCCR input-output table (ECLAC SUT-IOT repository). Viet Nam 2024: OECD TiVA output and NSO wages, Statistical Yearbook 2025.",
            "Morocco 2024: HCP, national accounts base 2014, supply and use table (branch CB0). Taiwan 2024: MOEA, factory operation census, table 6-1 (operating revenues and salaries). Nigeria 2012: NBS, manufacturing sector report 2010–2012 (formal sector). Argentina 2023: INDEC, supply and use table (output; wages n/a).",
            "Chile 2024: INE, annual national industrial survey (ENIA) 2024, tables 14 and 17. Thailand 2021: NSO, 2022 Business and Industrial Census, tables B and C.",
            "India 2024: MoSPI, Annual Survey of Industries 2024-25, Volume I, tables 2b and 4a. United States 2022: Census Bureau, 2022 Economic Census, table EC2231BASIC (NAICS 313 to 316). Indonesia 2024: BPS, Statistics of Indonesia Manufacturing Industry 2024, tables 4.3.1 and 4.6.1.",
            "Bilateral imports: OECD TiVA (2024). Employment by region: IBGE, CEMPRE 2024. Exchange rate: Central Bank of Brazil (SGS 3698).",
            "Every CSV row carries its source, date and definition note. UNIDO: ISIC Rev. 4, divisions 13+14+15, accessed 21 and 23 Dec 2026.",
        ],
        "rodape": "Itiberê L. G. C. Muarrek · AINU.Systems Research · Register of {d}.",
        "nav": "NTA profiles",
    },
}
UNIDO_LONGA = "UNIDO INDSTAT 2026, ISIC Rev. 4, divisões 13+14+15 (stat.unido.org, consulta de 21/12/2026)"
EN = {
    "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, atualizada em 30/09/2026), resultados de 2024; consulta de 23/12/2026": "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, updated 30 Sep 2026), 2024 results; accessed 23 Dec 2026",
    "KOSIS, Mining and Manufacturing Survey (DT_1FS1101 e DT_1FS1104, KSIC 13+14+15, 10+ pessoas, atualizadas em 10/04/2026), resultados de 2024; consulta de 23/12/2026": "KOSIS, Mining and Manufacturing Survey (DT_1FS1101 and DT_1FS1104, KSIC 13+14+15, 10+ persons, updated 10 Apr 2026), 2024 results; accessed 23 Dec 2026",
    "HCP, Comptes nationaux provisoires 2025, base 2014, tableau des ressources et des emplois 2024, branche CB0 (textile, habillement, cuir): production, salaires bruts, valeur ajoutée (hcp.ma/file/248119; consulta de 24/12/2026)": "HCP, provisional national accounts 2025, base 2014, supply and use table 2024, branch CB0 (textiles, apparel, leather): output, gross wages, value added (hcp.ma/file/248119; accessed 24 Dec 2026)",
    "MOEA (Taiwan), 113年工廠校正及營運調查報告, 表6-1, 紡織業 + 成衣及服飾品 + 皮革毛皮及其製品; produção = receita operacional das fábricas (全年營業收入), salários = 員工薪資; resultados de 2024; consulta de 24/12/2026": "MOEA (Taiwan), factory operation census report 2024, table 6-1, textiles + wearing apparel + leather; output = factories' operating revenues, wages = annual salary of employees; 2024 results; accessed 24 Dec 2026",
    "NBS (Nigéria), Nigerian Manufacturing Sector, Summary Report 2010-2012 (14/10/2014), tabelas 2.0 e 5.0, Textile, Apparel and Footwear, setor formal; salários = employee compensation (nigerianstat.gov.ng/download/260; consulta de 24/12/2026)": "NBS (Nigeria), Nigerian Manufacturing Sector, Summary Report 2010-2012 (14 Oct 2014), tables 2.0 and 5.0, Textile, Apparel and Footwear, formal sector; wages = employee compensation (nigerianstat.gov.ng/download/260; accessed 24 Dec 2026)",
    "INDEC, Cuadro de oferta y utilización 2023 (sh_cou_2023_06_26.xls), VBP a preços básicos, CIIU Rev. 3 divisões 17+18+19; salários do setor não constam do quadro; consulta de 24/12/2026": "INDEC, supply and use table 2023 (sh_cou_2023_06_26.xls), gross output at basic prices, ISIC Rev. 3 divisions 17+18+19; sector wages are not in the table; accessed 24 Dec 2026",
    "INE (Chile), Encuesta Nacional Industrial Anual (ENIA) 2024, quadros 14 e 17, CIIU Rev. 4 divisões 13+14+15; salários = remuneración pagada (I098); resultados de 2024 (ine.gob.cl; consulta de 25/12/2026)": "INE (Chile), annual national industrial survey (ENIA) 2024, tables 14 and 17, ISIC Rev. 4 divisions 13+14+15; wages = remuneration paid (I098); 2024 results (ine.gob.cl; accessed 25 Dec 2026)",
    "NSO (Tailândia), The 2022 Business and Industrial Census, Manufacturing Industry: Whole Kingdom, tabelas B e C, têxteis + vestuário + couro; salários = remuneration; resultados de 2021 (nso.go.th; consulta de 25/12/2026)": "NSO (Thailand), The 2022 Business and Industrial Census, Manufacturing Industry: Whole Kingdom, tables B and C, textiles + wearing apparel + leather; wages = remuneration; 2021 results (nso.go.th; accessed 25 Dec 2026)",
    "MoSPI (Índia), Annual Survey of Industries 2024-25, Volume I, tabelas 2b e 4a, NIC 13+14+15; salários = Wages and Salary sem bônus (conceito igual ao da UNIDO em 2022); ano fiscal 04/2024 a 03/2025 (microdata.gov.in/nada/index.php/catalog/309; consulta de 26/12/2026)": "MoSPI (India), Annual Survey of Industries 2024-25, Volume I, tables 2b and 4a, NIC 13+14+15; wages = Wages and Salary excluding bonus (same concept as UNIDO in 2022); fiscal year Apr 2024 to Mar 2025 (microdata.gov.in/nada/index.php/catalog/309; accessed 26 Dec 2026)",
    "U.S. Census Bureau, 2022 Economic Census, EC2231BASIC, NAICS 313+314+315+316; produção = value of shipments, salários = annual payroll (conceitos iguais aos da UNIDO em 2021); valor adicionado não divulgado (www2.census.gov/programs-surveys/economic-census/data/2022/sector31; consulta de 26/12/2026)": "U.S. Census Bureau, 2022 Economic Census, EC2231BASIC, NAICS 313+314+315+316; output = value of shipments, wages = annual payroll (same concepts as UNIDO in 2021); value added not disclosed (www2.census.gov/programs-surveys/economic-census/data/2022/sector31; accessed 26 Dec 2026)",
    "BPS (Indonésia), Statistik Industri Manufaktur Indonesia 2024 (catálogo 6103019, volume 13, 2026), empresas médias e grandes, divisões KBLI 13+14+15; produção e valor adicionado: tabela 4.6.1, p. 63; salários, horas extras e adicionais: tabela 4.3.1, p. 45 e 46; consulta de 30/12/2026": "BPS (Indonesia), Statistics of Indonesia Manufacturing Industry 2024 (catalogue 6103019, volume 13, 2026), medium and large enterprises, KBLI divisions 13+14+15; output and value added: table 4.6.1, p. 63; wages/salaries, overtime and allowances: table 4.3.1, p. 45-46; accessed 30 Dec 2026",
    "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, atualizada em 30/09/2026), resultados de 2024; consulta de 31/12/2026": "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, updated 30 Sep 2026), 2024 results; accessed 31 Dec 2026",
    "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, atualizada em 30/09/2026), resultados de 2024; euros convertidos em RON pelo câmbio médio de 2024 do Eurostat (ert_bil_eur_a: 4,9746); consulta de 31/12/2026": "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, updated 30 Sep 2026), 2024 results; euros converted to RON at Eurostat's 2024 average rate (ert_bil_eur_a: 4.9746); accessed 31 Dec 2026",
    "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, atualizada em 30/09/2026), resultados de 2024; euros convertidos em CZK pelo câmbio médio de 2024 do Eurostat (ert_bil_eur_a: 25,12); consulta de 31/12/2026": "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, updated 30 Sep 2026), 2024 results; euros converted to CZK at Eurostat's 2024 average rate (ert_bil_eur_a: 25.12); accessed 31 Dec 2026",
    "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, atualizada em 30/09/2026), resultados de 2024; euros convertidos em SEK pelo câmbio médio de 2024 do Eurostat (ert_bil_eur_a: 11,4325); consulta de 31/12/2026": "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, updated 30 Sep 2026), 2024 results; euros converted to SEK at Eurostat's 2024 average rate (ert_bil_eur_a: 11.4325); accessed 31 Dec 2026",
    "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, atualizada em 30/09/2026), resultados de 2024; euros convertidos em DKK pelo câmbio médio de 2024 do Eurostat (ert_bil_eur_a: 7,4589); consulta de 31/12/2026": "Eurostat, SBS (sbs_ovw_act, NACE C13+C14+C15, updated 30 Sep 2026), 2024 results; euros converted to DKK at Eurostat's 2024 average rate (ert_bil_eur_a: 7.4589); accessed 31 Dec 2026",
    "UNIDO INDSTAT 2026": "UNIDO INDSTAT 2026",
    "METI, 経済構造実態調査 2025, 産業別統計表 第4表 (divisões JSIC 11 e 20), resultados de 2024": "METI, Economic Structure Survey 2025, tables by industry, table 4 (JSIC divisions 11 and 20), 2024 results",
    "BCCR, matriz insumo-produto 2022 (CEPAL, repositório COU-MIP)": "BCCR, input-output table 2022 (ECLAC SUT-IOT repository)",
    "NBS (receita e emprego das empresas acima do porte mínimo, 2024); salário: Public Eye 2024, ponto médio de 6.000–10.000 yuan/mês": "NBS (revenue and employment of enterprises above designated size, 2024); wage: Public Eye 2024, midpoint of 6,000–10,000 yuan/month",
    "VP: OCDE TiVA 2026 (2024); SI: NSO, Anuário Estatístico 2025 (2024), em US$ pelo câmbio do Banco Mundial": "VP: OECD TiVA 2026 (2024); SI: NSO, Statistical Yearbook 2025 (2024), in US$ at the World Bank exchange rate",
    "SI = custo de pessoal (人件費) mais pagamentos a agências de trabalho temporário; conceito mais amplo que salários": "SI = personnel cost (人件費) plus payments to temporary-staff agencies; broader than wages",
    "SI = remuneração dos assalariados (inclui contribuições patronais); renda dos trabalhadores por conta própria fora do SI": "SI = compensation of employees (includes employer contributions); self-employed income outside SI",
    "sem dados do setor na UNIDO": "no sector data in UNIDO",
    "SI = emprego × salário efetivamente pago com horas extras (publicação independente)": "SI = employment × wage actually paid including overtime (independent publication)",
    "agregado da OCDE (demais da Europa), não é um país": "OECD aggregate (rest of Europe), not a country",
    "fora da UNIDO": "not covered by UNIDO",
    "fontes diferentes para VP e SI; no Brasil e na Itália a mesma combinação dá VP/SI até 10% acima da medida só da UNIDO. Renda média (NSO 2024): têxteis 11,63 e confecção 9,98 milhões de dong/mês": "different sources for VP and SI; in Brazil and Italy the same combination gives a VP/SI up to 10% above the UNIDO-only measure. Average income (NSO 2024): textiles 11.63 and garments 9.98 million dong/month",
}


def txt(v, lang: str) -> str:
    if v is None or pd.isna(v):
        return ""
    v = "UNIDO INDSTAT 2026" if v in (UNIDO_LONGA, UNIDO_LONGA.replace("21/12", "23/12")) else str(v)
    return html.escape(EN.get(v, v) if lang == "en" else v)


SIT = {"pt": {"realizado": "realizado", "n/d": "n/d"}, "en": {"realizado": "realized", "n/d": "n/a"}}


def secoes(lang: str, reg: pd.DataFrame, par: pd.DataFrame, res: pd.DataFrame, ter: pd.DataFrame) -> str:
    t = T[lang]
    r = reg[reg.principal & reg.pais.isin(set(par.concorrente) | set(REFERENCIAS))].copy()
    r["ordem"] = r.papel.map({"referência": 0, "referência e concorrente": 0}).fillna(1)
    r["nome"] = [unicodedata.normalize("NFKD", nome(x, lang)).encode("ascii", "ignore").decode() for x in r.pais]
    r = r.sort_values(["ordem", "nome"])
    b = tabela(t["b_cab"], [[nome(x.pais, lang), t["papel"][x.papel], "" if pd.isna(x.ano) else str(int(x.ano)), num(x.VP_SI, lang),
                             SIT[lang][x.status], txt(x.fonte, lang), txt(x.nota, lang)]
                            for x in r.itertuples()], {2, 3})
    rs = res.set_index("referencia").loc[REFERENCIAS]
    c = tabela(t["c_cab"], [[nome(i, lang), num(x.vp_si_referencia, lang), f"{int(x.concorrentes)} ({int(x.com_dado)})",
                             num(x.cobertura, lang, 0, True), num(x.arrecadacao_musd, lang, 0)] for i, x in rs.iterrows()], {1, 3, 4})
    det = ""
    for ref in REFERENCIAS:
        p = par[par.referencia == ref]
        det += f"<h3>{nome(ref, lang)}</h3>" + tabela(t["c_cab2"], [[nome(x.concorrente, lang), num(x.parte, lang, 1, True), num(x.vp_si_concorrente, lang),
                                                                     num(x.indice_paridade, lang, 3), num(x.aliquota, lang, 1, True),
                                                                     num(x.arrecadacao_musd, lang, 1)] for x in p.itertuples()], {1, 2, 3, 4, 5})
    brl = t["c_brl"].format(v=num(rs.loc["BRA", "arrecadacao_moeda_ref"], lang, 0))
    d = tabela(t["d_cab"], [[html.escape(x.regiao_imediata), html.escape(str(x.principais_municipios_do_setor)), num(x.ql_setor, lang),
                             num(x.emprego_setor, lang, 0), num(x.equalizacao_potencial_rmi, lang, 1)] for x in ter.head(N_POLOS).itertuples()], {2, 3, 4})
    lis = "".join(f"<li>{x}</li>" for x in t["e_li"])
    return f"""<div data-lang="{lang}">
  <p class="eyebrow">{t['eyebrow']}</p>
  <h1>{t['h1']}</h1>
  <p class="lead">{t['lead']}</p>
  <p>{t['esc']}</p>
  <h2>{t['a_h']}</h2><p class="f">{t['a_f']}</p><p>{t['a_p']}</p>
  <h2>{t['b_h']}</h2><p>{t['b_p']}</p>{b}
  <h2>{t['c_h']}</h2><p>{t['c_p']}</p>{c}<p class="nota">{brl}</p>
  <h3>{t['c_det']}</h3>{det}
  <h2>{t['d_h']}</h2><p>{t['d_p'].format(n=N_POLOS, t=len(ter))}</p>{d}
  <h2>{t['e_h']}</h2><ul>{lis}</ul>
</div>"""


def pagina() -> str:
    reg = pd.read_csv(REG / "vp_si.csv")
    par = pd.read_csv(REG / "paridade.csv")
    res = pd.read_csv(REG / "paridade_resumo.csv")
    ter = pd.read_csv(REG / "saida_territorial_BRA_G2.csv")
    data = reg.data.iloc[0]
    dd = f"{data[8:10]}/{data[5:7]}/{data[:4]}"
    partes = "\n".join(secoes(l, reg, par, res, ter) for l in ("pt", "en"))
    return f"""<!DOCTYPE html>
<html lang="pt">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{T['pt']['titulo']}</title>
  <meta name="description" content="{T['pt']['desc']}">
  <meta name="robots" content="index, follow">
  <link rel="icon" type="image/png" href="../Ainu.png">
  <link rel="canonical" href="https://ainu.systems/ivat/">
  <style>{CSS}  </style>
</head>
<body>
<nav>
  <a class="nav-logo" href="../">AINU.SYSTEMS</a>
  <div class="nav-right">
    <a href="../perfis-nta/"><span data-lang="pt">{T['pt']['nav']}</span><span data-lang="en">{T['en']['nav']}</span></a>
    <a id="lp" href="?lang=pt">PT</a><a id="le" href="?lang=en">EN</a>
  </div>
</nav>
<main>
{partes}
</main>
<footer>
  <p><span data-lang="pt">{T['pt']['rodape'].format(d=dd)}</span><span data-lang="en">{T['en']['rodape'].format(d=data)}</span></p>
</footer>
<script>
(function () {{
  var pedido = new URLSearchParams(location.search).get('lang');
  var salvo = null; try {{ salvo = localStorage.getItem('ainu_lang'); }} catch (e) {{}}
  var nav = (navigator.language || 'pt').slice(0, 2);
  function normaliza(l) {{ return l === 'pt' ? 'pt' : (l ? 'en' : null); }}
  var lang = normaliza(pedido) || normaliza(salvo) || (nav === 'pt' ? 'pt' : 'en');
  document.documentElement.lang = lang;
  document.getElementById('l' + lang[0]).className = 'on';
  document.title = lang === 'pt' ? {json.dumps(T['pt']['titulo'], ensure_ascii=False)} : {json.dumps(T['en']['titulo'], ensure_ascii=False)};
}})();
</script>
</body>
</html>
"""


def main() -> None:
    PAGINA.mkdir(parents=True, exist_ok=True)
    (PAGINA / "index.html").write_text(pagina(), encoding="utf-8")
    for a in ARQS:
        shutil.copyfile(REG / a, PAGINA / a)
    # só as referências e os concorrentes delas; os demais países dependem da liberação do autor (22/12/2026)
    reg = pd.read_csv(REG / "vp_si.csv", dtype=str, keep_default_na=False)
    visiveis = set(pd.read_csv(REG / "paridade.csv").concorrente) | set(REFERENCIAS)
    reg[reg.pais.isin(visiveis)].to_csv(PAGINA / "vp_si.csv", index=False, lineterminator="\n")
    mapa = RAIZ / "landing" / "ainu-systems" / "sitemap.xml"
    x = mapa.read_bytes().decode("utf-8")
    if "ainu.systems/ivat/" not in x:
        nl = "\r\n" if "\r\n" in x else "\n"
        data = pd.read_csv(REG / "vp_si.csv").data.iloc[0]
        bloco = (f"  <url>{nl}    <loc>https://ainu.systems/ivat/</loc>{nl}    <lastmod>{data}</lastmod>{nl}"
                 f"    <changefreq>weekly</changefreq>{nl}    <priority>0.6</priority>{nl}  </url>{nl}")
        mapa.write_bytes(x.replace("</urlset>", bloco + "</urlset>").encode("utf-8"))
    print("ok:", PAGINA / "index.html", f"({(PAGINA / 'index.html').stat().st_size // 1024} KB)")
    # página restrita (autor, 21/12/2026): vai para app/ainu_systems/restritas/ivat/, com login
    import runpy
    runpy.run_path(str(RAIZ / "scripts" / "site_ainu" / "restringir.py"), run_name="restringir")["aplicar"]()


if __name__ == "__main__":
    main()
