"""
Bloco "Última atualização / Novo:" abaixo do logo das duas landings (ainu.systems e narayama.live), em 9 idiomas.

Como usar: ao publicar uma mudança, edite DATA_SITE e ITENS abaixo (uma lista curta e objetiva por site, em todos os
idiomas) e rode  python scripts/atualizar_novidades.py . O script reescreve só os trechos marcados com NOV nos dois
index.html (CSS, bloco HTML sob o logo e as chaves nov_* de cada idioma); é idempotente.

Regra de conteúdo: só o que é verdade na versão publicada; cada item uma linha; sem adjetivos.
Traduções feitas por IA, sem revisão nativa (como no resto das landings).
"""

import json
import re
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = {
    "ainu-systems": RAIZ / "site_ainu" / "home_base.html",  # fonte; depois rode scripts/site_ainu/montar_site.py
    # narayama.live: desde 29/12/2026 a home é gerada por scripts/narayama_live/home/montar_home.py, sem bloco de novidades
}

# data por site: cada um só muda de data quando muda de fato
DATA_SITE = {"ainu-systems": date(2026, 12, 31), "narayama-live": date(2026, 12, 3)}
IDIOMAS = ["pt", "en", "es", "fr", "ko", "it", "zh", "ja", "fi"]

# --------------------------------------------------------------------------- textos fixos
ULTIMA = {  # rótulo + separador; a data vem formatada abaixo
    "pt": "Última atualização: ", "en": "Last updated: ", "es": "Última actualización: ", "fr": "Dernière mise à jour : ",
    "ko": "최종 업데이트: ", "it": "Ultimo aggiornamento: ", "zh": "最近更新：", "ja": "最終更新：", "fi": "Viimeksi päivitetty: ",
}
ROTULO = {  # por site: "Novo:" quando há novidade própria; "Atualizado:" quando só houve reprocessamento
    "ainu-systems": {
        "pt": "Novo:", "en": "New:", "es": "Novedades:", "fr": "Nouveau :", "ko": "새 소식:", "it": "Novità:",
        "zh": "新增：", "ja": "新着：", "fi": "Uutta:",
    },
    "narayama-live": {
        "pt": "Novo:", "en": "New:", "es": "Novedades:", "fr": "Nouveau :", "ko": "새 소식:", "it": "Novità:",
        "zh": "新增：", "ja": "新着：", "fi": "Uutta:",
    },
}


def data_fmt(lang: str, site: str) -> str:
    d = DATA_SITE[site]
    mes_en = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][d.month - 1]
    return {
        "pt": f"{d.day:02d}/{d.month:02d}/{d.year}", "es": f"{d.day:02d}/{d.month:02d}/{d.year}",
        "fr": f"{d.day:02d}/{d.month:02d}/{d.year}", "it": f"{d.day:02d}/{d.month:02d}/{d.year}",
        "en": f"{d.day} {mes_en} {d.year}", "fi": f"{d.day}.{d.month}.{d.year}",
        "ja": f"{d.year}年{d.month}月{d.day}日", "zh": f"{d.year}年{d.month}月{d.day}日",
        "ko": f"{d.year}년 {d.month}월 {d.day}일",
    }[lang]


# --------------------------------------------------------------------------- o que mudou (edite aqui)
ITENS = {
    "ainu-systems": {
        "pt": [
            "O Reino Unido passa a aparecer pelos seus quatro países, Inglaterra, Escócia, País de Gales e Irlanda do Norte, no <a href=\"?lang=pt#rank\">ranking do N*</a>, na página do N*, no app e no narayama.live: o N* cobre 33 países; o conjunto do Reino Unido vai em nota (*). Fontes: ONS, NRS e NISRA.",
            "Tendência mantida e volta a 2,1, a mesma regra do narayama.live, na página Pressão entre gerações, no quadro de pessoas ocupadas em 2099 e, no app, na Tabela Geracional, na Simulação geracional e na Condição média: a TFR segue a queda medida desde o seu ponto mais alto entre 1999 e 2024, no mesmo ritmo; a volta começa no ano em que o N* do país cai abaixo de 0,71 e chega a 2,1 em 25 anos; idades e mortalidade de 2024, sem migração. O Paper 3 e a página Emprego por criança seguem com a Tendência da ONU.",
            "Contribuição entre gerações e Contas por Coorte: o cuidado dos filhos sem pagamento passa a entrar no Japão (conta oficial de 2021) e na Costa Rica (Banco Central e pesquisa de uso do tempo de 2022). O que o casal põe nos filhos passa de 12,3% para 19,1% da renda no Japão e de 20,4% para 27,3% na Costa Rica. O cuidado a idosos continua n/d nos dois países.",
            "Página nova: <a href=\"ivat/?lang=pt\">IVAT, paridade setorial em calçados e vestuário</a> (Brasil, Itália, Japão, Coreia do Sul e Costa Rica): razão VP/SI, índice de paridade, alíquota de equalização e polos do Brasil, com os dados em CSV.",
            "Nova página inicial: N*, URSS e circularidade.",
            "Páginas novas: <a href=\"urss/\">URSS</a> e <a href=\"circularidade/\">circularidade</a>.",
            "Página inicial: quadro <a href=\"?lang=pt#cg-quem\">Quem paga o consumo dos Descendentes</a> (família, Estado já descontados os tributos, trabalho próprio, ativos e outros), para Itália, Coreia do Sul, Japão e Costa Rica; os anos das contas diferem entre os países. Leitura complementar, fora do working paper.",
            "No app (colaboradores): na Condição média, razão de suporte econômica (renda do trabalho ÷ consumo, perfis NTA constantes) em 21 países, Tendência e Meta, em 2024, 2050 e 2099. Cenário condicional, não previsão.",
            "No app (colaboradores): na ficha econômica da URSS, a parte do consumo dos filhos paga pela família passa a ser a medida nas contas de transferências (Itália 57,7%, Japão 40,8%, Coreia do Sul 51,1%, Costa Rica 61,4%); parte da renda do casal para um filho: 20%, 12%, 22% e 21%. Leitura complementar, fora do working paper.",
            "Página inicial: duas leituras ao lado do N* e seção <a href=\"?lang=pt#pressao\">Pressão entre gerações</a>: três gráficos em pizza (quem são, quem ganha com o trabalho e com quanto ficam no consumo), contribuintes por aposentado de 2024 a 2099 com a fecundidade de hoje, esquema de gerações com fecundidade 1,0, parte da renda do trabalho que vai aos aposentados, as duas saídas e o descendente de hoje, para Itália, Coreia do Sul, Japão e Costa Rica; a leitura é tese do autor; a divisão com e sem filhos é simulada. Leitura complementar, fora do working paper.",
            "Página inicial: seção <a href=\"?lang=pt#contribuicao\">Contribuição entre gerações</a>, com Descendentes, URSS com filhos, adultos sem filhos e Ascendentes: renda do trabalho, consumo, Estado, empregos estimados, quem entrega a quem (dinheiro, impostos e cuidado sem pagamento), conta por adulto e retorno de simetria do casal, para Itália, Coreia do Sul, Japão e Costa Rica; n/d onde não há dado; a divisão com e sem filhos é simulada. Leitura complementar, fora do working paper.",
            "No app (colaboradores): página Qualidade de Vida: Itália 2024 (Eurostat) por tipo de domicílio, com renda, pobreza, superlotação, dificuldade para fechar o mês e privação; Japão 2024 (MHLW), o dinheiro de cada domicílio; e, pela OCDE, superlotação por idade e pobreza infantil (valores medidos nos gráficos; o Japão não está no de superlotação). Leitura complementar, fora do working paper.",
            "No app (colaboradores): na ficha econômica da URSS, contas por ano do adulto avulso, da dupla sem filhos e da URSS com 1, 2 e 3 filhos, com as horas sem pagamento com os filhos, e o idoso avulso; em Contas por Coorte, as mesmas horas a dois preços (custo de contratação e salário-hora de mulher e homem). Itália, Japão, Coreia do Sul e Costa Rica; n/d onde não há dado; nas horas a dois preços, Japão e Costa Rica são simulação. Leitura complementar, fora do working paper.",
            "No app (colaboradores): página Contas por Coorte para Itália, Coreia do Sul, Japão e Costa Rica: o que Descendentes, URSS com filhos, adultos sem filhos e Ascendentes recebem, entregam e conservam; razões do Narayama Invertido; investimento do casal com a fecundidade de cada país; valor de simetria (ρ 0,75); quem põe nas crianças e nos jovens. A divisão com e sem filhos é simulada; Japão e Costa Rica sem horas sem remuneração. Leitura complementar, fora do working paper.",
            "Japão: o perfil NTA de 2019 (consumo e renda do trabalho) passa a vir da planilha oficial do IPSS, versão 3.0: participação no consumo de 17,9 / 41,8 / 40,3 % e janela de superávit dos 25 aos 61 anos; <a href=\"perfis-nta/?lang=pt\">Perfis NTA</a>, PDFs, Diretório e ficha da URSS atualizados (empregos por um filho: 0,26, era 0,27). O N* e o Paper 3 não mudam.",
            "No app (colaboradores): ficha econômica da URSS em Contas por Nascimentos, com unidades sem filhos e com filhos em blocos separados, para Itália, Japão, Coreia do Sul e Costa Rica: empregos por ano, anos de trabalho adulto, gasto do domicílio e trabalho sem remuneração de homem e mulher; n/d onde não há dado. Leitura complementar, fora do working paper.",
            "URSS: a tipologia padrão, adaptada e recombinada substitui a condição Ativa, Cumprida ou Inativa; página inicial com o mote e o custo concentrado, benefício socializado, e leitura complementar no <a href=\"metodo-paper3/?lang=pt#urss-complemento-pt\">método do Paper 3</a> e nos <a href=\"perfis-nta/?lang=pt\">Perfis NTA</a>. Os papers publicados não mudam.",
            "No app (colaboradores): comparação com e sem migração na Simulação e na Condição média, razão Ascendentes por Descendente, premissas da contração geracional, glossários ampliados, matriz de diagnóstico no Diretório, fundamento do Dividendo e leitura da curva em J.",
            "Página inicial: logo menor com a pergunta ao lado, quadro “N* em 30 segundos” e ranking do N*_Obs de 30 países (cores = zona provisória; países do Paper 3 em destaque), com tabela de dados e link para o CSV.",
            "Seção “Infraestrutura científica e arquitetura conceitual”: esquema mostra o Framework Narayama ramificando em AINU.Systems (colaboradores) e Narayama.live (aberto, URL próprio); Narayama.live ganha card próprio; a Flor de Narayama (1 pétala implementada, 4 em agenda) ilustra o card e o painel do Framework.",
            "Curva em J do Paper 3 (Costa Rica, Itália e Coreia do Sul) no painel “Conhecer as contas por nascimentos”: renda de quem forma o futuro na Meta menos na Tendência, com e sem o retorno da demanda, mesma escala nos 3 países para comparar a profundidade do vale.",
            "Perfis NTA por idade de 21 países (dez incluídos: Rússia, Suécia, Tailândia, Austrália, Polônia, África do Sul, Indonésia, Alemanha, Chile e Costa Rica), com a parcela de cada coorte no consumo: <a href=\"perfis-nta/\">ver a página</a>.",
            "Paper 3, versão 2.7: a Coreia do Sul passa ao perfil do KOSIS (2024): 0,31 emprego por criança e vale da curva em J de −20,9% (era 0,30 e −19,7%); páginas de cálculos, método, simulador e PDFs atualizados.",
            "Paper 3: simulador de empregos por criança e curva em J no app (Itália, Coreia do Sul e Costa Rica), com páginas públicas de método e de cálculos.",
            "Perfis da NTA atualizados: Coreia do Sul pelo KOSIS (2024, série oficial) e Japão pelo IPSS (2019, versão 3.0); fichas dos dois com o consumo por coorte recalculado.",
            "Paper 3 publicado como working paper: texto integral, versão resumida e artigo em PDF, em português e inglês (DOI do texto integral no Zenodo).",
            "Diretório: fichas da Itália e da Coreia do Sul alinhadas ao perfil C30/D70; CFCc da Coreia recalculado com a NTA 2019 (campos sem método reproduzível ficam em branco, com nota).",
            "Coreia do Sul: perfil estrutural C50/D50 → C30/D70, ao lado da Itália (cortes e N* inalterados).",
            "Página “Condição média” (colaboradores): os países marcados (*) passam a ser os do Paper 3: Itália, Coreia do Sul e Costa Rica.",
            "Costa Rica no panorama (agora 12 países, igual ao narayama.live); card da Coreia do Sul corrigido para 0,48.",
            "Itália (C50/D50 → C30/D70) e Coreia do Sul (C80/D20 → C50/D50): perfis revistos pela regra de TFT por fonte; N*_Obs 2024 da Coreia 0,456 → 0,484 (Itália inalterado).",
            "Costa Rica: perfil estrutural passou de C100 para C50/D50 (julgamento do autor); N*_Obs 2024 de 1,25 para 1,32, ainda na zona de equilíbrio.",
            "Mais 2 países incluídos (Costa Rica e Paraguai): o índice N* agora cobre 30 países.",
            "Página “Condição média” (colaboradores): fecundidade a 2,1 contra a tendência da ONU, de 2024 a 2099.",
            "A simulação por coorte inclui Costa Rica e Paraguai.",
        ],
        "en": [
            "The United Kingdom is now shown by its four countries, England, Scotland, Wales and Northern Ireland, in the <a href=\"?lang=en#rank\">N* ranking</a>, on the N* page, in the app and on narayama.live: N* covers 33 countries; the United Kingdom as a whole is given in a note (*). Sources: ONS, NRS and NISRA.",
            "Sustained trend and return to 2.1, the same rule as narayama.live, on the Pressure between generations page, in the chart of people employed in 2099 and, in the app, in the Generational Table, the Generational simulation and the Average condition: the TFR follows the decline measured since its highest point between 1999 and 2024, at the same pace; the return starts in the year the country's N* falls below 0.71 and reaches 2.1 in 25 years; 2024 ages and mortality, no migration. Paper 3 and the Employment per child page still use the UN trend.",
            "Contribution between generations and Accounts by cohort: unpaid childcare now enters for Japan (official account, 2021) and Costa Rica (Central Bank and time-use survey, 2022). What the couple puts into the children goes from 12.3% to 19.1% of income in Japan and from 20.4% to 27.3% in Costa Rica. Care of older people remains n/a in both countries.",
            "New page: <a href=\"ivat/?lang=en\">IVAT, sector parity in footwear and apparel</a> (Brazil, Italy, Japan, South Korea and Costa Rica): VP/SI ratio, parity index, equalization rate and Brazil's hubs, with the data as CSV.",
            "New home page: N*, URSS and circularity.",
            "New pages: <a href=\"urss/en/\">URSS</a> and <a href=\"circularidade/en/\">circularity</a>.",
            "Home page: <a href=\"?lang=en#cg-quem\">Who pays for the Descendants' consumption</a> chart (family, State net of taxes, own work, assets and other), for Italy, South Korea, Japan and Costa Rica; account years differ between countries. Complementary reading, not part of the working paper.",
            "In the app (collaborators): in Average condition, the economic support ratio (labour income ÷ consumption, constant NTA profiles) for 21 countries, Trend and Target, in 2024, 2050 and 2099. A conditional scenario, not a forecast.",
            "In the app (collaborators): in the URSS economic sheet, the share of children's consumption paid by the family is now the one measured in the transfer accounts (Italy 57.7%, Japan 40.8%, South Korea 51.1%, Costa Rica 61.4%); share of the couple's income for one child: 20%, 12%, 22% and 21%. Complementary reading, not part of the working paper.",
            "Home page: two readings beside N* and a new <a href=\"?lang=en#pressao\">Pressure between generations</a> section: three pie charts (who they are, who earns from work and what they end up with in consumption), contributors per retiree from 2024 to 2099 at today's fertility, a scheme of generations at fertility 1.0, the share of labour income going to retirees, the two ways out and today's descendant, for Italy, South Korea, Japan and Costa Rica; the reading is the author's thesis; the split with and without children is simulated. Complementary reading, not part of the working paper.",
            "Home page: <a href=\"?lang=en#contribuicao\">Contribution between generations</a> section, with Descendants, URSS with children, adults without children and Ascendants: labour income, consumption, the State, estimated jobs, who gives to whom (money, taxes and unpaid care), account per adult and the couple's symmetry return, for Italy, South Korea, Japan and Costa Rica; n/a where there is no data; the split with and without children is simulated. Complementary reading, not part of the working paper.",
            "In the app (collaborators): Quality of Life page: Italy 2024 (Eurostat) by household type, with income, poverty, overcrowding, making ends meet and deprivation; Japan 2024 (MHLW), each household's money; and, from the OECD, overcrowding by age and child poverty (values measured from the charts; Japan is not in the overcrowding one). Complementary reading, not part of the working paper.",
            "In the app (collaborators): in the URSS economic sheet, annual accounts for the single adult, the couple without children and the URSS with 1, 2 and 3 children, with the unpaid hours with the children, and the older person living alone; in Accounts by Cohort, the same hours at two prices (hiring cost and the hourly pay of women and men). Italy, Japan, South Korea and Costa Rica; n/a where there is no data; in the two-price hours, Japan and Costa Rica are a simulation. Complementary reading, not part of the working paper.",
            "In the app (collaborators): Accounts by Cohort page for Italy, South Korea, Japan and Costa Rica: what Descendants, URSS with children, adults without children and Ascendants receive, give and keep; Inverted Narayama ratios; the couple's investment at each country's fertility; symmetry value (ρ 0.75); who puts money and care into children and young people. The split with and without children is simulated; no unpaid hours for Japan and Costa Rica. Complementary reading, not part of the working paper.",
            "Japan: the 2019 NTA profile (consumption and labor income) now comes from the official IPSS spreadsheet, version 3.0: consumption shares of 17.9 / 41.8 / 40.3% and a surplus window from age 25 to 61; <a href=\"perfis-nta/?lang=en\">NTA profiles</a>, PDFs, Directory and URSS sheet updated (jobs per one child: 0.26, was 0.27). N* and Paper 3 are unchanged.",
            "In the app (collaborators): URSS economic sheet in Accounts by Births, with units without children and with children in separate blocks, for Italy, Japan, South Korea and Costa Rica: jobs per year, years of adult work, household spending and unpaid work of men and women; n/a where there is no data. Complementary reading, not part of the working paper.",
            "URSS: the standard, adapted and recombined typology replaces the Active, Fulfilled or Inactive condition; home page with the motto and concentrated cost, socialized benefit, and further reading on the <a href=\"metodo-paper3/?lang=en#urss-complemento-en\">Paper 3 method</a> and <a href=\"perfis-nta/?lang=en\">NTA profiles</a> pages. The published papers are unchanged.",
            "In the app (collaborators): comparison with and without migration in the Simulation and Average condition pages, Ascendants-per-Descendant ratio, premises of generational contraction, expanded glossaries, diagnostic matrix in the Directory, basis of the Dividend and a reading of the J-curve.",
            "Home page: smaller logo with the question beside it, an “N* in 30 seconds” box and a ranking of N*_Obs for 30 countries (colours = provisional zone; Paper 3 countries highlighted), with a data table and a link to the CSV.",
            "“Scientific infrastructure and conceptual architecture” section: a diagram shows the Narayama Framework branching into AINU.Systems (collaborators) and Narayama.live (open, own URL); Narayama.live gets its own card; the Narayama Flower (1 pillar implemented, 4 on the research agenda) illustrates the card and the Framework panel.",
            "Paper 3's J-curve (Costa Rica, Italy and South Korea) in the “Explore the accounts by births” panel: income of those shaping the future under the Target minus the Trend, with and without demand return, same scale across the 3 countries to compare the depth of the trough.",
            "NTA age profiles of 21 countries (ten added: Russia, Sweden, Thailand, Australia, Poland, South Africa, Indonesia, Germany, Chile and Costa Rica), with each cohort’s share of consumption: <a href=\"perfis-nta/\">see the page</a>.",
            "Paper 3, version 2.7: South Korea moves to the KOSIS profile (2024): 0.31 jobs per child and a J-curve trough of −20.9% (was 0.30 and −19.7%); calculations and method pages, simulator and PDFs updated.",
            "Paper 3: simulator of jobs per child and the J-curve in the app (Italy, South Korea and Costa Rica), with public method and calculations pages.",
            "NTA profiles updated: South Korea from KOSIS (2024, official series) and Japan from IPSS (2019, version 3.0); both country sheets with consumption by cohort recalculated.",
            "Paper 3 published as a working paper: full text, abridged version and article as PDFs, in Portuguese and English (full-text DOI on Zenodo).",
            "Directory: Italy and South Korea profiles aligned to C30/D70; Korea’s consumption by cohort recalculated with the 2019 NTA (fields without a reproducible method are left blank, with a note).",
            "South Korea: structural profile C50/D50 → C30/D70, alongside Italy (cut-offs and N* unchanged).",
            "“Average condition” page (collaborators): the marked countries (*) are now those of Paper 3: Italy, South Korea and Costa Rica.",
            "Costa Rica added to the overview (now 12 countries, same as narayama.live); South Korea’s card corrected to 0.48.",
            "Italy (C50/D50 → C30/D70) and South Korea (C80/D20 → C50/D50): profiles revised by the fertility-by-source rule; Korea’s 2024 N*_Obs 0.456 → 0.484 (Italy unchanged).",
            "Costa Rica: structural profile changed from C100 to C50/D50 (author’s judgment); 2024 N*_Obs from 1.25 to 1.32, still in the equilibrium zone.",
            "2 more countries added (Costa Rica and Paraguay): the N* index now covers 30 countries.",
            "New “Average condition” page (collaborators): fertility at 2.1 vs. the UN trend, 2024–2099.",
            "The cohort simulation now includes Costa Rica and Paraguay.",
        ],
    },
    "narayama-live": {
        "pt": [
            "Publicações: Paper 3, “O emprego que nascerá”.",
            "Renovação insuficiente (“Como ler o N*”) e, no app, “estoque não é fluxo”.",
        ],
        "en": [
            "Publications: Paper 3, “The job that will be born”.",
            "Insufficient renewal (“How to read N*”) and, in the app, “a stock is not a flow”.",
        ],
        "es": [
            "Publicaciones: Paper 3, «The job that will be born».",
            "Renovación insuficiente («Cómo leer el N*») y, en la app, «el stock no es el flujo».",
        ],
        "fr": [
            "Publications : Paper 3, « The job that will be born ».",
            "Renouvellement insuffisant (« Comment lire le N* ») et, dans l’application, « un stock n’est pas un flux ».",
        ],
        "ko": [
            "출판물: Paper 3, ‘The job that will be born’.",
            "불충분한 갱신(‘N* 읽는 법’)과, 앱의 ‘저량은 유량이 아니다’.",
        ],
        "it": [
            "Pubblicazioni: Paper 3, «The job that will be born».",
            "Rinnovamento insufficiente («Come leggere l'N*») e, nell'app, «lo stock non è il flusso».",
        ],
        "zh": [
            "出版物：Paper 3《The job that will be born》。",
            "更新不足（“如何解读N*”），以及应用内的“存量不是流量”。",
        ],
        "ja": [
            "出版物：Paper 3「The job that will be born」。",
            "不十分な更新（「N*の読み方」）と、アプリ内の「ストックはフローではない」。",
        ],
        "fi": [
            "Julkaisut: Paper 3, ”The job that will be born”.",
            "Riittämätön uusiutuminen (”Näin luet N*:ää”) ja sovelluksessa ”kanta ei ole virta”.",
        ],
    },
}

# Data de cada item da lista completa do ainu.systems (mesma ordem de ITENS["ainu-systems"], do mais novo ao mais antigo;
# datas dos commits que publicaram cada item). A lista completa vai para ainu.systems/novidades/ (só PT e EN, como as
# demais subpáginas); a landing mostra apenas o RESUMO abaixo (2 linhas) e o link para essa página.
DATAS_AINU = [
    date(2026, 12, 31),
    date(2026, 12, 29),
    date(2026, 12, 27),
    date(2026, 12, 21),
    date(2026, 12, 20), date(2026, 12, 20),
    date(2026, 12, 8), date(2026, 12, 8), date(2026, 12, 8),
    date(2026, 12, 5), date(2026, 12, 5), date(2026, 12, 5), date(2026, 12, 5), date(2026, 12, 5), date(2026, 12, 5), date(2026, 12, 5),
    date(2026, 12, 3), date(2026, 12, 3),
    date(2026, 11, 22), date(2026, 11, 22), date(2026, 11, 22), date(2026, 11, 18), date(2026, 11, 17), date(2026, 11, 17), date(2026, 11, 15), date(2026, 11, 14),
    date(2026, 11, 12), date(2026, 11, 11), date(2026, 11, 11), date(2026, 11, 11), date(2026, 11, 11),
    date(2026, 11, 11), date(2026, 11, 10), date(2026, 11, 10), date(2026, 11, 10),
]
assert len(DATAS_AINU) == len(ITENS["ainu-systems"]["pt"]) == len(ITENS["ainu-systems"]["en"])

# RESUMO: o que aparece sob o logo da landing (2 itens curtos); links relativos à landing
RESUMO = {
    "ainu-systems": {
        "pt": ["<a href=\"indice-narayama/\">N*, Índice de Narayama</a>: 33 países, com os quatro do Reino Unido em separado.",
               "<a href=\"pressao/\">Pressão entre gerações</a>: tendência mantida, a mesma regra do narayama.live."],
        "en": ["<a href=\"indice-narayama/en/\">N*, Narayama Index</a>: 33 countries, with the four of the United Kingdom shown separately.",
               "<a href=\"pressao/?lang=en\">Pressure between generations</a>: sustained trend, the same rule as narayama.live."],
        "es": ["<a href=\"indice-narayama/en/\">N*, Índice de Narayama</a>: 33 países, con los cuatro del Reino Unido por separado.",
               "<a href=\"pressao/?lang=es\">Presión entre generaciones</a>: tendencia mantenida, la misma regla de narayama.live."],
        "fr": ["<a href=\"indice-narayama/en/\">N*, Indice de Narayama</a> : 33 pays, avec les quatre du Royaume-Uni séparément.",
               "<a href=\"pressao/?lang=fr\">Pression entre générations</a> : tendance maintenue, la même règle que narayama.live."],
        "ko": ["<a href=\"indice-narayama/en/\">N*, 나라야마 지수</a>: 33개국, 영국은 네 나라로 나누어 표시.",
               "<a href=\"pressao/?lang=ko\">세대 간 압력</a>: 추세 지속, narayama.live와 같은 규칙."],
        "it": ["<a href=\"indice-narayama/en/\">N*, Indice di Narayama</a>: 33 paesi, con i quattro del Regno Unito separati.",
               "<a href=\"pressao/?lang=it\">Pressione tra generazioni</a>: tendenza mantenuta, la stessa regola di narayama.live."],
        "zh": ["<a href=\"indice-narayama/en/\">N*, 楢山指数</a>：33个国家，英国按其四个组成国分别列出。",
               "<a href=\"pressao/?lang=zh\">代际压力</a>：趋势延续，与narayama.live采用同一规则。"],
        "ja": ["<a href=\"indice-narayama/en/\">N*, ナラヤマ指数</a>：33か国、英国は4か国に分けて表示。",
               "<a href=\"pressao/?lang=ja\">世代間の圧力</a>：趨勢が続いた場合、narayama.liveと同じ規則。"],
        "fi": ["<a href=\"indice-narayama/en/\">N*, Narayama-indeksi</a>: 33 maata, Yhdistyneen kuningaskunnan neljä maata erikseen.",
               "<a href=\"pressao/?lang=fi\">Sukupolvien välinen paine</a>: jatkuva trendi, sama sääntö kuin narayama.livessä."],
    },
}
VER_TODAS = {  # link para a lista completa, só no ainu.systems
    "pt": "Todas as novidades →", "en": "All updates →", "es": "Todas las novedades →", "fr": "Toutes les nouveautés →",
    "ko": "모든 새 소식 →", "it": "Tutte le novità →", "zh": "全部更新 →", "ja": "すべての更新 →", "fi": "Kaikki päivitykset →",
}


def itens_landing(site: str, lang: str) -> str:
    """HTML da lista sob o logo: ainu.systems = resumo + link; narayama.live = a lista própria."""
    if site in RESUMO:
        return lista_html(RESUMO[site][lang]) + f'<li class="nov-todas"><a href="novidades/">{VER_TODAS[lang]}</a></li>'
    return lista_html(ITENS[site][lang])


# --------------------------------------------------------------------------- CSS e HTML
CSS = """/* NOV-CSS-BEGIN */
    .novidades {
      margin: -1.2rem 0 1.9rem;
      max-width: 36rem;
      width: 100%;
      font-size: 0.82rem;
      line-height: 1.5;
      color: var(--ink-soft);
      text-align: left;
    }
    .novidades .nov-data {
      font-family: var(--f-mono);
      font-size: 0.7rem;
      letter-spacing: 0.08em;
      text-align: center;
      margin-bottom: 0.7rem;
    }
    .novidades .nov-rotulo { font-weight: 700; color: var(--sky); margin-bottom: 0.2rem; }
    .novidades .nov-lista { margin: 0; padding: 0 0 0 1.1rem; border-left: 2px solid var(--divider); list-style: none; }
    .novidades .nov-lista li { margin: 0.15rem 0 0.15rem 0.2rem; }
    .novidades .nov-lista li::before { content: "·"; color: var(--sky); font-weight: 700; margin-right: 0.45rem; margin-left: -0.9rem; }
    .novidades .nov-lista li.nov-todas { margin-top: 0.35rem; }
    .novidades .nov-lista li.nov-todas::before { content: ""; margin: 0; }
    .novidades .nov-lista li.nov-todas a { font-weight: 600; }
    /* NOV-CSS-END */"""


def lista_html(itens):
    return "".join(f"<li>{i}</li>" for i in itens)


def bloco_html(site: str) -> str:
    return (
        "<!-- NOV-BEGIN -->\n"
        '    <div class="novidades">\n'
        f'      <p class="nov-data" data-i18n="nov_ultima">{ULTIMA["pt"]}{data_fmt("pt", site)}</p>\n'
        f'      <p class="nov-rotulo" data-i18n="nov_novo">{ROTULO[site]["pt"]}</p>\n'
        f'      <ul class="nov-lista" data-i18n="nov_lista">{itens_landing(site, "pt")}</ul>\n'
        "    </div>\n"
        "    <!-- NOV-END -->"
    )


def chaves_idioma(site: str, lang: str, ident: str) -> str:
    j = lambda s: json.dumps(s, ensure_ascii=False)
    return "".join(
        f"{ident}{k}: {j(v)}, // NOV\n"
        for k, v in (
            ("nov_ultima", ULTIMA[lang] + data_fmt(lang, site)),
            ("nov_novo", ROTULO[site][lang]),
            ("nov_lista", itens_landing(site, lang)),
        )
    )


def aplicar(site: str, caminho: Path) -> None:
    bruto = caminho.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in bruto else "\n"
    s = bruto.replace("\r\n", "\n")

    # 1) limpa o que já foi inserido
    s = re.sub(r"[ \t]*/\* NOV-CSS-BEGIN \*/.*?/\* NOV-CSS-END \*/\n?", "", s, flags=re.S)
    s = re.sub(r"[ \t]*<!-- NOV-BEGIN -->.*?<!-- NOV-END -->\n?", "", s, flags=re.S)
    s = re.sub(r"^[ \t]*nov_\w+: .*// NOV\n", "", s, flags=re.M)

    # 2) CSS antes do primeiro </style>
    assert s.count("</style>") >= 1
    s = s.replace("</style>", CSS + "\n  </style>", 1)

    # 3) HTML: depois do marcador <!-- NOV-ANCHOR --> (topo novo do ainu.systems, com o logo ao lado da pergunta);
    #    nas páginas sem o marcador, logo depois da imagem do logo do hero
    m = re.search(r"(<!-- NOV-ANCHOR -->\n)", s) or re.search(r'(<img [^>]*class="hero-logo"[^>]*>\n)', s)
    assert m, f"{site}: ponto de inserção do bloco de novidades não encontrado"
    s = s[: m.end()] + "    " + bloco_html(site) + "\n" + s[m.end():]

    # 4) chaves em cada idioma
    for lang in IDIOMAS:
        m = re.search(rf"^(\s*){lang}: \{{\n", s, flags=re.M)
        assert m, f"{site}: bloco do idioma {lang} não encontrado"
        ident = m.group(1) + "  "
        s = s[: m.end()] + chaves_idioma(site, lang, ident) + s[m.end():]

    caminho.write_bytes(s.replace("\n", nl).encode("utf-8"))

    # sitemap.xml: a data de modificação acompanha a data das novidades
    mapa = RAIZ / "landing" / site / "sitemap.xml"
    if mapa.exists():
        x = mapa.read_bytes().decode("utf-8")
        # ainu.systems: só a página de novidades (a home é datada por montar_site.py; as demais têm data própria)
        alvo = r"(<loc>https://ainu\.systems/novidades/</loc>\s*<lastmod>)[^<]*" if site == "ainu-systems" else r"(<lastmod>)[^<]*"
        x = re.sub(alvo, rf"\g<1>{DATA_SITE[site].isoformat()}", x)
        mapa.write_bytes(x.encode("utf-8"))
    print("ok", site, caminho.relative_to(RAIZ))


PAGINA_LISTA = RAIZ / "landing" / "ainu-systems" / "novidades" / "index.html"
MESES_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def gerar_pagina_lista() -> None:
    """ainu.systems/novidades/: lista completa e datada (PT e EN), do mais novo ao mais antigo."""

    def grupos(lang):
        por_dia = {}  # dict mantém a ordem de inserção (mais novo primeiro)
        for d, texto in zip(DATAS_AINU, ITENS["ainu-systems"][lang]):
            por_dia.setdefault(d, []).append(texto)
        saida = []
        for d, textos in por_dia.items():
            rot = f"{d.day:02d}/{d.month:02d}/{d.year}" if lang == "pt" else f"{d.day} {MESES_EN[d.month - 1]} {d.year}"
            saida.append(f"<h2>{rot}</h2><ul>{lista_html(textos)}</ul>")
        # os itens são escritos com links relativos à raiz do site; esta página fica um nível abaixo, em novidades/
        return re.sub(r'href="(?!https?:|\.\./|#)', 'href="../', "".join(saida))

    ult = DATA_SITE["ainu-systems"]
    pagina = f"""<!DOCTYPE html>
<html lang="pt">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Novidades | AINU.Systems</title>
  <meta name="description" content="Lista datada das atualizações do ainu.systems: perfis NTA, Paper 3, simulador, países incluídos e revisões de perfis.">
  <meta name="robots" content="index, follow">
  <link rel="icon" type="image/png" href="../Ainu.png">
  <link rel="canonical" href="https://ainu.systems/novidades/">
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;1,500&family=JetBrains+Mono:wght@400;500&display=swap');
    :root {{ --ink:#0D1B2A; --ink-soft:#3D5166; --sky:#1B6CA8; --glow:#6E92A8; --paper:#F7F9FB; --divider:#D8E4EE; --white:#FFFFFF;
            --f-body:'Inter', system-ui, sans-serif; --f-mono:'JetBrains Mono','Courier New',monospace; }}
    * {{ box-sizing: border-box; }}
    body {{ margin:0; font-family:var(--f-body); color:var(--ink); background:var(--paper); line-height:1.6; }}
    nav {{ position:sticky; top:0; z-index:5; background:var(--white); border-bottom:1px solid var(--divider); display:flex; align-items:center; justify-content:space-between; padding:.7rem 1.2rem; }}
    .nav-logo {{ font-family:var(--f-mono); letter-spacing:.14em; font-size:.8rem; color:var(--sky); text-decoration:none; }}
    .nav-right a {{ font-size:.85rem; color:var(--ink-soft); text-decoration:none; margin-left:1rem; }}
    .nav-right a:hover, .nav-right a.on {{ color:var(--sky); }}
    .nav-right a.on {{ font-weight:600; }}
    main {{ max-width:760px; margin:0 auto; padding:2rem 1.2rem 4rem; }}
    .eyebrow {{ font-family:var(--f-mono); font-size:.72rem; letter-spacing:.14em; text-transform:uppercase; color:var(--glow); margin:0; }}
    h1 {{ font-size:clamp(1.7rem,4.5vw,2.2rem); line-height:1.2; margin:.4rem 0 .6rem; }}
    h2 {{ font-family:var(--f-mono); font-size:.85rem; letter-spacing:.06em; color:var(--sky); margin:1.8rem 0 .3rem; padding-top:.9rem; border-top:1px solid var(--divider); }}
    p, li {{ color:var(--ink-soft); }}
    ul {{ margin:.2rem 0; padding-left:1.2rem; }}
    li {{ margin:.35rem 0; }}
    a {{ color:var(--sky); }}
    footer {{ max-width:760px; margin:0 auto; padding:0 1.2rem 3rem; font-size:.85rem; color:var(--ink-soft); }}
    [data-lang] {{ display:none; }}
    html[lang="pt"] [data-lang="pt"], html[lang="en"] [data-lang="en"] {{ display:block; }}
    html[lang="pt"] span[data-lang="pt"], html[lang="en"] span[data-lang="en"] {{ display:inline; }}
  </style>
</head>
<body>
<nav>
  <a class="nav-logo" href="../">AINU.SYSTEMS</a>
  <div class="nav-right">
    <a href="../"><span data-lang="pt">Início</span><span data-lang="en">Home</span></a>
    <a id="lp" href="?lang=pt">PT</a><a id="le" href="?lang=en">EN</a>
  </div>
</nav>
<main>
<div data-lang="pt">
  <p class="eyebrow">AINU.Systems</p>
  <h1>Todas as novidades</h1>
  <p>Atualizações do site, da mais recente à mais antiga, com a data de publicação. Última atualização: {ult.day:02d}/{ult.month:02d}/{ult.year}.</p>
  {grupos("pt")}
</div>
<div data-lang="en">
  <p class="eyebrow">AINU.Systems</p>
  <h1>All updates</h1>
  <p>Site updates, newest first, with the publication date. Last updated: {ult.day} {MESES_EN[ult.month - 1]} {ult.year}. This page is available in Portuguese and English.</p>
  {grupos("en")}
</div>
</main>
<footer>
  <p><span data-lang="pt">Itiberê L. G. C. Muarrek · AINU.Systems Research (pesquisa independente).</span><span data-lang="en">Itiberê L. G. C. Muarrek · AINU.Systems Research (independent research).</span></p>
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
  document.title = lang === 'pt' ? "Novidades | AINU.Systems" : "Updates | AINU.Systems";
}})();
</script>
</body>
</html>
"""
    PAGINA_LISTA.parent.mkdir(exist_ok=True)
    PAGINA_LISTA.write_bytes(pagina.encode("utf-8"))
    print("ok lista", PAGINA_LISTA.relative_to(RAIZ))


if __name__ == "__main__":
    for site, caminho in PAGINAS.items():
        aplicar(site, caminho)
    gerar_pagina_lista()
    # "Todas as novidades" é restrita (autor, 21/12/2026): rode depois scripts/site_ainu/montar_site.py, que a leva ao app
