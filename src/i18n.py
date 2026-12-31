"""
Internacionalização (i18n) do AINU-Narayama — narayama.live e ainu.systems.

Seletor de idioma no topo da página (barra superior), 9 idiomas: PT
(padrão/fonte), EN, ES, JA, KO, IT, FI, FR, ZH. Decisão do autor,
2026-07-18: os dois sites recebem o seletor.

Convenção de tradução: termos técnicos definidos pela tese (N\\*, PEC,
PEEC, PEA, NGII_Obs, N_Base, Fator_Ger, Fator_Aloc, TFR,
P_eq, P_tendência, DDI, NTA) permanecem INALTERADOS em todos os
idiomas — são o vocabulário próprio do índice, não palavras comuns
(mesmo princípio de docs/feedback_significado_termos_da_tese.md: o
significado desses termos vem do texto da tese, a tradução não deve
reinterpretá-los). Só a prosa ao redor é traduzida.

Mecanismo: idioma persiste via query param `?lang=xx` (link
compartilhável, sem duplicar sessão) — ver `idioma_atual()` e
`seletor_idioma()`. Traduções ausentes caem em PT (nunca quebra,
nunca mostra a chave crua).

Qualidade: traduções PT->EN/ES/IT/FR feitas com alta confiança.
PT->JA/KO/FI/ZH feitas com cuidado, mas SEM revisão nativa — sinalizado
ao autor no registro técnico desta mudança; recomendável revisão por
falante nativo antes de divulgação ampla nesses 4 idiomas.
"""

from __future__ import annotations

import streamlit as st

from src.i18n_urss import UI as UI_URSS, verbetes_app

IDIOMA_PADRAO = "pt"

IDIOMAS: dict[str, str] = {
    "pt": "Português",
    "en": "English",
    "es": "Español",
    "ja": "日本語",
    "ko": "한국어",
    "it": "Italiano",
    "fi": "Suomi",
    "fr": "Français",
    "zh": "中文",
}

# -----------------------------------------------------------------------
# Nomes dos países (30) — tradução padrão/geográfica, não interpretativa.
# -----------------------------------------------------------------------

NOMES_PAISES: dict[str, dict[str, str]] = {
    "ARG": {"pt": "Argentina", "en": "Argentina", "es": "Argentina", "ja": "アルゼンチン", "ko": "아르헨티나", "it": "Argentina", "fi": "Argentiina", "fr": "Argentine", "zh": "阿根廷"},
    "AUS": {"pt": "Austrália", "en": "Australia", "es": "Australia", "ja": "オーストラリア", "ko": "호주", "it": "Australia", "fi": "Australia", "fr": "Australie", "zh": "澳大利亚"},
    "BRA": {"pt": "Brasil", "en": "Brazil", "es": "Brasil", "ja": "ブラジル", "ko": "브라질", "it": "Brasile", "fi": "Brasilia", "fr": "Brésil", "zh": "巴西"},
    "CHL": {"pt": "Chile", "en": "Chile", "es": "Chile", "ja": "チリ", "ko": "칠레", "it": "Cile", "fi": "Chile", "fr": "Chili", "zh": "智利"},
    "CRI": {"pt": "Costa Rica", "en": "Costa Rica", "es": "Costa Rica", "ja": "コスタリカ", "ko": "코스타리카", "it": "Costa Rica", "fi": "Costa Rica", "fr": "Costa Rica", "zh": "哥斯达黎加"},
    "PRY": {"pt": "Paraguai", "en": "Paraguay", "es": "Paraguay", "ja": "パラグアイ", "ko": "파라과이", "it": "Paraguay", "fi": "Paraguay", "fr": "Paraguay", "zh": "巴拉圭"},
    "CHN": {"pt": "China", "en": "China", "es": "China", "ja": "中国", "ko": "중국", "it": "Cina", "fi": "Kiina", "fr": "Chine", "zh": "中国"},
    "COD": {"pt": "República Democrática do Congo", "en": "Democratic Republic of the Congo", "es": "República Democrática del Congo", "ja": "コンゴ民主共和国", "ko": "콩고민주공화국", "it": "Repubblica Democratica del Congo", "fi": "Kongon demokraattinen tasavalta", "fr": "République démocratique du Congo", "zh": "刚果民主共和国"},
    "DEU": {"pt": "Alemanha", "en": "Germany", "es": "Alemania", "ja": "ドイツ", "ko": "독일", "it": "Germania", "fi": "Saksa", "fr": "Allemagne", "zh": "德国"},
    "EGY": {"pt": "Egito", "en": "Egypt", "es": "Egipto", "ja": "エジプト", "ko": "이집트", "it": "Egitto", "fi": "Egypti", "fr": "Égypte", "zh": "埃及"},
    "ETH": {"pt": "Etiópia", "en": "Ethiopia", "es": "Etiopía", "ja": "エチオピア", "ko": "에티오피아", "it": "Etiopia", "fi": "Etiopia", "fr": "Éthiopie", "zh": "埃塞俄比亚"},
    "FRA": {"pt": "França", "en": "France", "es": "Francia", "ja": "フランス", "ko": "프랑스", "it": "Francia", "fi": "Ranska", "fr": "France", "zh": "法国"},
    "GBR": {"pt": "Reino Unido", "en": "United Kingdom", "es": "Reino Unido", "ja": "イギリス", "ko": "영국", "it": "Regno Unito", "fi": "Yhdistynyt kuningaskunta", "fr": "Royaume-Uni", "zh": "英国"},
    "ENG": {"pt": "Inglaterra", "en": "England", "es": "Inglaterra", "ja": "イングランド", "ko": "잉글랜드", "it": "Inghilterra", "fi": "Englanti", "fr": "Angleterre", "zh": "英格兰"},
    "SCT": {"pt": "Escócia", "en": "Scotland", "es": "Escocia", "ja": "スコットランド", "ko": "스코틀랜드", "it": "Scozia", "fi": "Skotlanti", "fr": "Écosse", "zh": "苏格兰"},
    "WLS": {"pt": "País de Gales", "en": "Wales", "es": "Gales", "ja": "ウェールズ", "ko": "웨일스", "it": "Galles", "fi": "Wales", "fr": "Pays de Galles", "zh": "威尔士"},
    "NIR": {"pt": "Irlanda do Norte", "en": "Northern Ireland", "es": "Irlanda del Norte", "ja": "北アイルランド", "ko": "북아일랜드", "it": "Irlanda del Nord", "fi": "Pohjois-Irlanti", "fr": "Irlande du Nord", "zh": "北爱尔兰"},
    "IDN": {"pt": "Indonésia", "en": "Indonesia", "es": "Indonesia", "ja": "インドネシア", "ko": "인도네시아", "it": "Indonesia", "fi": "Indonesia", "fr": "Indonésie", "zh": "印度尼西亚"},
    "IND": {"pt": "Índia", "en": "India", "es": "India", "ja": "インド", "ko": "인도", "it": "India", "fi": "Intia", "fr": "Inde", "zh": "印度"},
    "IRN": {"pt": "Irã", "en": "Iran", "es": "Irán", "ja": "イラン", "ko": "이란", "it": "Iran", "fi": "Iran", "fr": "Iran", "zh": "伊朗"},
    "ITA": {"pt": "Itália", "en": "Italy", "es": "Italia", "ja": "イタリア", "ko": "이탈리아", "it": "Italia", "fi": "Italia", "fr": "Italie", "zh": "意大利"},
    "JPN": {"pt": "Japão", "en": "Japan", "es": "Japón", "ja": "日本", "ko": "일본", "it": "Giappone", "fi": "Japani", "fr": "Japon", "zh": "日本"},
    "KOR": {"pt": "Coreia do Sul", "en": "South Korea", "es": "Corea del Sur", "ja": "韓国", "ko": "대한민국", "it": "Corea del Sud", "fi": "Etelä-Korea", "fr": "Corée du Sud", "zh": "韩国"},
    "MAR": {"pt": "Marrocos", "en": "Morocco", "es": "Marruecos", "ja": "モロッコ", "ko": "모로코", "it": "Marocco", "fi": "Marokko", "fr": "Maroc", "zh": "摩洛哥"},
    "MEX": {"pt": "México", "en": "Mexico", "es": "México", "ja": "メキシコ", "ko": "멕시코", "it": "Messico", "fi": "Meksiko", "fr": "Mexique", "zh": "墨西哥"},
    "NGA": {"pt": "Nigéria", "en": "Nigeria", "es": "Nigeria", "ja": "ナイジェリア", "ko": "나이지리아", "it": "Nigeria", "fi": "Nigeria", "fr": "Nigéria", "zh": "尼日利亚"},
    "POL": {"pt": "Polônia", "en": "Poland", "es": "Polonia", "ja": "ポーランド", "ko": "폴란드", "it": "Polonia", "fi": "Puola", "fr": "Pologne", "zh": "波兰"},
    "RUS": {"pt": "Rússia", "en": "Russia", "es": "Rusia", "ja": "ロシア", "ko": "러시아", "it": "Russia", "fi": "Venäjä", "fr": "Russie", "zh": "俄罗斯"},
    "SAU": {"pt": "Arábia Saudita", "en": "Saudi Arabia", "es": "Arabia Saudita", "ja": "サウジアラビア", "ko": "사우디아라비아", "it": "Arabia Saudita", "fi": "Saudi-Arabia", "fr": "Arabie saoudite", "zh": "沙特阿拉伯"},
    "SWE": {"pt": "Suécia", "en": "Sweden", "es": "Suecia", "ja": "スウェーデン", "ko": "스웨덴", "it": "Svezia", "fi": "Ruotsi", "fr": "Suède", "zh": "瑞典"},
    "THA": {"pt": "Tailândia", "en": "Thailand", "es": "Tailandia", "ja": "タイ", "ko": "태국", "it": "Tailandia", "fi": "Thaimaa", "fr": "Thaïlande", "zh": "泰国"},
    "USA": {"pt": "Estados Unidos", "en": "United States", "es": "Estados Unidos", "ja": "アメリカ合衆国", "ko": "미국", "it": "Stati Uniti", "fi": "Yhdysvallat", "fr": "États-Unis", "zh": "美国"},
    "VNM": {"pt": "Vietnã", "en": "Vietnam", "es": "Vietnam", "ja": "ベトナム", "ko": "베트남", "it": "Vietnam", "fi": "Vietnam", "fr": "Vietnam", "zh": "越南"},
    "ZAF": {"pt": "África do Sul", "en": "South Africa", "es": "Sudáfrica", "ja": "南アフリカ", "ko": "남아프리카공화국", "it": "Sudafrica", "fi": "Etelä-Afrikka", "fr": "Afrique du Sud", "zh": "南非"},
}

# -----------------------------------------------------------------------
# Zonas do N\\* (5) — acrônimo (PEC/PEEC/PEA) mantido em todo idioma: é o
# código próprio do índice, não uma sigla da língua portuguesa comum.
# -----------------------------------------------------------------------

ZONAS: dict[str, dict[str, str]] = {
    "Colapso de Narayama (PEC)": {
        "pt": "Colapso de Narayama (PEC)", "en": "Narayama Collapse (PEC)",
        "es": "Colapso de Narayama (PEC)", "ja": "ナラヤマ崩壊 (PEC)",
        "ko": "나라야마 붕괴 (PEC)", "it": "Collasso di Narayama (PEC)",
        "fi": "Narayama-romahdus (PEC)", "fr": "Effondrement de Narayama (PEC)",
        "zh": "楢山崩溃 (PEC)",
    },
    "Tensão Acelerada": {
        "pt": "Tensão Acelerada", "en": "Accelerated Tension",
        "es": "Tensión Acelerada", "ja": "加速的緊張", "ko": "가속 긴장",
        "it": "Tensione Accelerata", "fi": "Kiihtyvä jännite",
        "fr": "Tension accélérée", "zh": "加速紧张",
    },
    "Ponto de Equilíbrio Autossustentável (PEA)": {
        "pt": "Ponto de Equilíbrio Autossustentável (PEA)", "en": "Self-Sustaining Equilibrium Point (PEA)",
        "es": "Punto de Equilibrio Autosostenible (PEA)", "ja": "自己持続的均衡点 (PEA)",
        "ko": "자립 균형점 (PEA)", "it": "Punto di Equilibrio Autosostenibile (PEA)",
        "fi": "Itseään ylläpitävä tasapainopiste (PEA)", "fr": "Point d'équilibre autosuffisant (PEA)",
        "zh": "自我可持续均衡点 (PEA)",
    },
    "Tensão Populacional": {
        "pt": "Tensão Populacional", "en": "Population Tension",
        "es": "Tensión Poblacional", "ja": "人口的緊張", "ko": "인구 긴장",
        "it": "Tensione Demografica", "fi": "Väestöjännite",
        "fr": "Tension démographique", "zh": "人口紧张",
    },
    "Saturação por Excesso de Contingente (PEEC)": {
        "pt": "Saturação por Excesso de Contingente (PEEC)", "en": "Population Excess Saturation (PEEC)",
        "es": "Saturación por Exceso de Contingente (PEEC)", "ja": "人口過剰飽和 (PEEC)",
        "ko": "과잉 인구 포화 (PEEC)", "it": "Saturazione per Eccesso Demografico (PEEC)",
        "fi": "Väestöylijäämän kyllästymä (PEEC)", "fr": "Saturation par excès démographique (PEEC)",
        "zh": "人口过剩饱和 (PEEC)",
    },
}

# -----------------------------------------------------------------------
# Regiões (12, filtro do ainu.systems) — os códigos de "perfil"
# (A35/B40/C25 etc.) já são alfanuméricos e não precisam de tradução.
# -----------------------------------------------------------------------

REGIOES: dict[str, dict[str, str]] = {
    "América do Norte": {"pt": "América do Norte", "en": "North America", "es": "América del Norte", "ja": "北米", "ko": "북아메리카", "it": "Nord America", "fi": "Pohjois-Amerikka", "fr": "Amérique du Nord", "zh": "北美洲"},
    "América do Sul": {"pt": "América do Sul", "en": "South America", "es": "América del Sur", "ja": "南米", "ko": "남아메리카", "it": "Sud America", "fi": "Etelä-Amerikka", "fr": "Amérique du Sud", "zh": "南美洲"},
    "Europa Ocidental": {"pt": "Europa Ocidental", "en": "Western Europe", "es": "Europa Occidental", "ja": "西ヨーロッパ", "ko": "서유럽", "it": "Europa Occidentale", "fi": "Länsi-Eurooppa", "fr": "Europe occidentale", "zh": "西欧"},
    "Europa Oriental": {"pt": "Europa Oriental", "en": "Eastern Europe", "es": "Europa Oriental", "ja": "東ヨーロッパ", "ko": "동유럽", "it": "Europa Orientale", "fi": "Itä-Eurooppa", "fr": "Europe orientale", "zh": "东欧"},
    "Eurásia": {"pt": "Eurásia", "en": "Eurasia", "es": "Eurasia", "ja": "ユーラシア", "ko": "유라시아", "it": "Eurasia", "fi": "Euraasia", "fr": "Eurasie", "zh": "欧亚大陆"},
    "Oceania": {"pt": "Oceania", "en": "Oceania", "es": "Oceanía", "ja": "オセアニア", "ko": "오세아니아", "it": "Oceania", "fi": "Oseania", "fr": "Océanie", "zh": "大洋洲"},
    "Oriente Médio": {"pt": "Oriente Médio", "en": "Middle East", "es": "Oriente Medio", "ja": "中東", "ko": "중동", "it": "Medio Oriente", "fi": "Lähi-itä", "fr": "Moyen-Orient", "zh": "中东"},
    "África Subsaariana": {"pt": "África Subsaariana", "en": "Sub-Saharan Africa", "es": "África Subsahariana", "ja": "サハラ以南アフリカ", "ko": "사하라 이남 아프리카", "it": "Africa Subsahariana", "fi": "Saharan eteläpuolinen Afrikka", "fr": "Afrique subsaharienne", "zh": "撒哈拉以南非洲"},
    "África do Norte": {"pt": "África do Norte", "en": "North Africa", "es": "África del Norte", "ja": "北アフリカ", "ko": "북아프리카", "it": "Africa del Nord", "fi": "Pohjois-Afrikka", "fr": "Afrique du Nord", "zh": "北非"},
    "Ásia Meridional": {"pt": "Ásia Meridional", "en": "South Asia", "es": "Asia Meridional", "ja": "南アジア", "ko": "남아시아", "it": "Asia Meridionale", "fi": "Etelä-Aasia", "fr": "Asie du Sud", "zh": "南亚"},
    "Ásia Oriental": {"pt": "Ásia Oriental", "en": "East Asia", "es": "Asia Oriental", "ja": "東アジア", "ko": "동아시아", "it": "Asia Orientale", "fi": "Itä-Aasia", "fr": "Asie de l'Est", "zh": "东亚"},
    "Ásia Sudeste": {"pt": "Ásia Sudeste", "en": "Southeast Asia", "es": "Sudeste Asiático", "ja": "東南アジア", "ko": "동남아시아", "it": "Sud-est asiatico", "fi": "Kaakkois-Aasia", "fr": "Asie du Sud-Est", "zh": "东南亚"},
}

# -----------------------------------------------------------------------
# Sufixo de milhões nos cards ("345mi" -> "345M" fora do PT — evita
# depender de unidades numéricas próprias do CJK, como 万/億).
# -----------------------------------------------------------------------

SUFIXO_MILHOES: dict[str, str] = {
    "pt": "mi", "en": "M", "es": "M", "ja": "M", "ko": "M",
    "it": "M", "fi": "M", "fr": "M", "zh": "M",
}

SEM_DADO: dict[str, str] = {
    "pt": "s/d", "en": "n/a", "es": "s/d", "ja": "N/A", "ko": "N/A",
    "it": "n/d", "fi": "N/A", "fr": "n/d", "zh": "N/A",
}

# -----------------------------------------------------------------------
# Textos da interface.
# -----------------------------------------------------------------------

T: dict[str, dict[str, str]] = {
    # --- Compartilhado entre os dois sites -----------------------------
    "n_star_header_destaque": {
        "pt": "N\\* — 12 países (2024)",
        "en": "N\\* — 12 Countries (2024)",
        "es": "N\\* — 12 países (2024)",
        "ja": "N\\* — 12か国（2024年）",
        "ko": "N\\* — 12개국 (2024)",
        "it": "N\\* — 12 paesi (2024)",
        "fi": "N\\* — 12 maata (2024)",
        "fr": "N\\* — 12 pays (2024)",
        "zh": "N\\* — 12个国家（2024年）",
    },
    "bar_chart_title": {
        "pt": "N\\* por país (2024)", "en": "N\\* by country (2024)",
        "es": "N\\* por país (2024)", "ja": "国別N\\*（2024年）", "ko": "국가별 N\\* (2024)",
        "it": "N\\* per paese (2024)", "fi": "N\\* maittain (2024)",
        "fr": "N\\* par pays (2024)", "zh": "各国N\\*（2024年）",
    },
    "tabela_geracional_header": {
        "pt": "Tabela Geracional de Narayama", "en": "Narayama Generational Table",
        "es": "Tabla Generacional de Narayama", "ja": "ナラヤマ世代表",
        "ko": "나라야마 세대 표", "it": "Tabella Generazionale di Narayama",
        "fi": "Narayaman sukupolvitaulukko", "fr": "Tableau générationnel de Narayama",
        "zh": "楢山世代表",
    },
    "indice_narayama_seta": {
        "pt": "Índice Narayama →", "en": "Narayama Index →", "es": "Índice Narayama →",
        "ja": "ナラヤマ指数 →", "ko": "나라야마 지수 →", "it": "Indice Narayama →",
        "fi": "Narayama-indeksi →", "fr": "Indice Narayama →", "zh": "楢山指数 →",
    },
    "col_pais": {
        "pt": "País", "en": "Country", "es": "País", "ja": "国", "ko": "국가",
        "it": "Paese", "fi": "Maa", "fr": "Pays", "zh": "国家",
    },
    "col_status": {
        "pt": "Status", "en": "Status", "es": "Estado", "ja": "状態", "ko": "상태",
        "it": "Stato", "fi": "Tila", "fr": "Statut", "zh": "状态",
    },

    # --- narayama.live ---------------------------------------------------
    "narayama_subtitulo": {
        "pt": "Termômetro do Índice de Narayama Sistêmico",
        "en": "Thermometer of the Systemic Narayama Index",
        "es": "Termómetro del Índice de Narayama Sistémico",
        "ja": "システミック・ナラヤマ指数の温度計",
        "ko": "체계적 나라야마 지수 온도계",
        "it": "Termometro dell'Indice di Narayama Sistemico",
        "fi": "Systeemisen Narayama-indeksin lämpömittari",
        "fr": "Thermomètre de l'indice de Narayama systémique",
        "zh": "系统性楢山指数温度计",
    },
    "narayama_intro": {
        "pt": "Acompanhe, de forma simples, a capacidade de renovação geracional de 12 países ao final de um ciclo de 25 anos — com base em pesquisa independente \"Do Dilema de Narayama ao Oikoceno Civilizacional\" (V1_1). Para análises detalhadas e simulações, veja [ainu.systems](https://ainu.systems).",
        "en": "Track, in simple terms, the generational renewal capacity of 12 countries at the end of a 25-year cycle — based on independent research \"From Narayama's Dilemma to the Civilizational Oikocene\" (V1_1). For detailed analysis and simulations, see [ainu.systems](https://ainu.systems).",
        "es": "Siga, de forma simple, la capacidad de renovación generacional de 12 países al final de un ciclo de 25 años — según la investigación independiente \"Del Dilema de Narayama al Oikoceno Civilizacional\" (V1_1). Para análisis detallados y simulaciones, vea [ainu.systems](https://ainu.systems).",
        "ja": "独立研究『ナラヤマのジレンマから文明的オイコセーンへ』（V1_1）に基づき、25年周期の終わりにおける12か国の世代更新能力をシンプルに追跡します。詳細な分析やシミュレーションについては[ainu.systems](https://ainu.systems)をご覧ください。",
        "ko": "독립 연구 『나라야마의 딜레마에서 문명적 오이코세까지』(V1_1)를 바탕으로, 25년 주기가 끝나는 시점의 12개국 세대 재생산 능력을 간단히 살펴봅니다. 자세한 분석과 시뮬레이션은 [ainu.systems](https://ainu.systems)에서 확인하세요.",
        "it": "Segui, in modo semplice, la capacità di rinnovamento generazionale di 12 paesi al termine di un ciclo di 25 anni — sulla base di una ricerca indipendente \"Dal Dilemma di Narayama all'Oikocene Civilizzazionale\" (V1_1). Per analisi dettagliate e simulazioni, vedi [ainu.systems](https://ainu.systems).",
        "fi": "Seuraa yksinkertaisesti 12 maan sukupolvien uusiutumiskykyä 25 vuoden syklin lopussa — perustuen itsenäiseen tutkimukseen \"Narayaman dilemmasta sivilisaation Oikoseeniin\" (V1_1). Yksityiskohtaista analyysia ja simulaatioita varten katso [ainu.systems](https://ainu.systems).",
        "fr": "Suivez, de façon simple, la capacité de renouvellement générationnel de 12 pays à la fin d'un cycle de 25 ans — d'après une recherche indépendante \"Du Dilemme de Narayama à l'Oïcocène Civilisationnel\" (V1_1). Pour des analyses détaillées et des simulations, voir [ainu.systems](https://ainu.systems).",
        "zh": "基于独立研究《从楢山难题到文明世的宜居纪》(V1_1)，简明呈现12个国家在25年周期结束时的世代更新能力。详细分析与模拟请见[ainu.systems](https://ainu.systems)。",
    },
    # narayama.live/tabela-geracional/ (33 países); narayama_intro continua sendo a do aplicativo, que mostra 12
    "tabela_geracional_intro": {
        "pt": "Acompanhe, de forma simples, a capacidade de renovação geracional de 33 países ao final de um ciclo de 25 anos — com base em pesquisa independente \"Do Dilema de Narayama ao Oikoceno Civilizacional\". Para análises detalhadas e simulações, veja [ainu.systems](https://ainu.systems).",
        "en": "Track, in simple terms, the generational renewal capacity of 33 countries at the end of a 25-year cycle — based on independent research \"From Narayama's Dilemma to the Civilizational Oikocene\". For detailed analysis and simulations, see [ainu.systems](https://ainu.systems).",
        "es": "Siga, de forma simple, la capacidad de renovación generacional de 33 países al final de un ciclo de 25 años — según la investigación independiente \"Del Dilema de Narayama al Oikoceno Civilizacional\". Para análisis detallados y simulaciones, vea [ainu.systems](https://ainu.systems).",
        "ja": "独立研究『ナラヤマのジレンマから文明的オイコセーンへ』に基づき、25年周期の終わりにおける33か国の世代更新能力をシンプルに追跡します。詳細な分析やシミュレーションについては[ainu.systems](https://ainu.systems)をご覧ください。",
        "ko": "독립 연구 『나라야마의 딜레마에서 문명적 오이코세까지』를 바탕으로, 25년 주기가 끝나는 시점의 33개국 세대 재생산 능력을 간단히 살펴봅니다. 자세한 분석과 시뮬레이션은 [ainu.systems](https://ainu.systems)에서 확인하세요.",
        "it": "Segui, in modo semplice, la capacità di rinnovamento generazionale di 33 paesi al termine di un ciclo di 25 anni — sulla base di una ricerca indipendente \"Dal Dilemma di Narayama all'Oikocene Civilizzazionale\". Per analisi dettagliate e simulazioni, vedi [ainu.systems](https://ainu.systems).",
        "fi": "Seuraa yksinkertaisesti 33 maan sukupolvien uusiutumiskykyä 25 vuoden syklin lopussa — perustuen itsenäiseen tutkimukseen \"Narayaman dilemmasta sivilisaation Oikoseeniin\". Yksityiskohtaista analyysia ja simulaatioita varten katso [ainu.systems](https://ainu.systems).",
        "fr": "Suivez, de façon simple, la capacité de renouvellement générationnel de 33 pays à la fin d'un cycle de 25 ans — d'après une recherche indépendante \"Du Dilemme de Narayama à l'Oïcocène Civilisationnel\". Pour des analyses détaillées et des simulations, voir [ainu.systems](https://ainu.systems).",
        "zh": "基于独立研究《从楢山难题到文明世的宜居纪》，简明呈现33个国家在25年周期结束时的世代更新能力。详细分析与模拟请见[ainu.systems](https://ainu.systems)。",
    },
    "narayama_info": {
        "pt": "**Como ler o N\\*:** não é uma nota de \"quanto maior, melhor\" — é um equilíbrio ao longo de 5 zonas. N\\* muito baixo indica **Colapso de Narayama (PEC)** (< 0,71): poucos nascimentos não repõem a geração legadora. Logo acima, **Tensão Acelerada** (0,71–0,90) já sinaliza risco antecipado de colapso. O ideal fica no meio da escala, faixa chamada de **Ponto de Equilíbrio Autossustentável (PEA)** (0,90–1,40). Logo acima disso, **Tensão Populacional** (1,40–2,00) já sinaliza risco antecipado de saturação. N\\* muito alto indica **Saturação por Excesso de Contingente (PEEC)** (≥ 2,00): crescimento populacional acelerado além da capacidade de absorção institucional. O farol institucional (+/n/-) ainda não aparece aqui: depende de dados de Contas de Transferências Nacionais (NTA) que este projeto ainda não tem — ver [ainu.systems](https://ainu.systems) para o detalhamento completo da metodologia.",
        "en": "**How to read N\\*:** it's not a \"higher is better\" score — it's a balance across 5 zones. A very low N\\* indicates **Narayama Collapse (PEC)** (< 0.71): too few births to replace the legator generation. Just above that, **Accelerated Tension** (0.71-0.90) already signals an early warning of collapse. The ideal sits in the middle of the scale, a range called **Self-Sustaining Equilibrium Point (PEA)** (0.90-1.40). Just above that, **Population Tension** (1.40-2.00) already signals an early warning of saturation. A very high N\\* indicates **Population Excess Saturation (PEEC)** (≥ 2.00): population growth accelerating beyond institutional absorption capacity. The institutional beacon (+/n/-) doesn't appear here yet: it depends on National Transfer Accounts (NTA) data this project doesn't have yet — see [ainu.systems](https://ainu.systems) for the full methodology.",
        "es": "**Cómo leer el N\\*:** no es una nota de \"cuanto más alto, mejor\" — es un equilibrio a lo largo de 5 zonas. Un N\\* muy bajo indica **Colapso de Narayama (PEC)** (< 0,71): pocos nacimientos no reponen a la generación legadora. Justo por encima, **Tensión Acelerada** (0,71–0,90) ya señala un riesgo temprano de colapso. Lo ideal está en el medio de la escala, franja llamada **Punto de Equilibrio Autosostenible (PEA)** (0,90–1,40). Justo por encima de eso, **Tensión Poblacional** (1,40–2,00) ya señala un riesgo temprano de saturación. Un N\\* muy alto indica **Saturación por Exceso de Contingente (PEEC)** (≥ 2,00): crecimiento poblacional acelerado más allá de la capacidad de absorción institucional. El farol institucional (+/n/-) todavía no aparece aquí: depende de datos de Cuentas de Transferencias Nacionales (NTA) que este proyecto aún no tiene — ver [ainu.systems](https://ainu.systems) para el detalle completo de la metodología.",
        "ja": "**N\\*の読み方：** 「高いほど良い」という指標ではなく、5つのゾーンにわたるバランスを示します。N\\*が非常に低い場合は **ナラヤマ崩壊(PEC)** (0.71未満)を示します：出生数が少なすぎて先代世代を置き換えられません。そのすぐ上の **加速的緊張** (0.71-0.90)は、崩壊の早期警戒シグナルです。理想は尺度の中央、**自己持続的均衡点(PEA)** (0.90-1.40)と呼ばれる範囲にあります。そのすぐ上の **人口的緊張** (1.40-2.00)は、飽和の早期警戒シグナルです。N\\*が非常に高い場合は **人口過剰飽和(PEEC)** (2.00以上)を示します：人口増加が制度的な受容能力を超えて加速しています。制度的ビーコン（+/n/-）はまだここには表示されません：本プロジェクトがまだ保有していないNational Transfer Accounts（NTA）のデータに依存するためです — 詳しい方法論は[ainu.systems](https://ainu.systems)をご覧ください。",
        "ko": "**N\\* 읽는 법:** \"높을수록 좋다\"는 점수가 아니라 5개 구역에 걸친 균형을 나타냅니다. N\\*가 매우 낮으면 **나라야마 붕괴(PEC)** (0.71 미만)를 의미합니다: 출생아 수가 너무 적어 이전 세대를 대체하지 못합니다. 바로 위의 **가속 긴장** (0.71-0.90)은 이미 붕괴의 조기 경고 신호입니다. 이상적인 값은 척도의 중간, **자립 균형점(PEA)** (0.90-1.40)이라 불리는 구간에 있습니다. 바로 위의 **인구 긴장** (1.40-2.00)은 이미 포화의 조기 경고 신호입니다. N\\*가 매우 높으면 **과잉 인구 포화(PEEC)** (2.00 이상)를 의미합니다: 인구 증가가 제도적 수용 능력을 넘어 가속화됩니다. 제도적 신호등(+/n/-)은 아직 여기에 표시되지 않습니다: 이 프로젝트가 아직 보유하지 않은 국민이전계정(NTA) 데이터에 의존하기 때문입니다 — 전체 방법론은 [ainu.systems](https://ainu.systems)를 참고하세요.",
        "it": "**Come leggere l'N\\*:** non è un punteggio \"più alto è meglio\" — è un equilibrio lungo 5 zone. Un N\\* molto basso indica **Collasso di Narayama (PEC)** (< 0,71): poche nascite non sostituiscono la generazione che lascia il lascito. Subito sopra, **Tensione Accelerata** (0,71–0,90) segnala già un rischio precoce di collasso. L'ideale sta nel mezzo della scala, fascia chiamata **Punto di Equilibrio Autosostenibile (PEA)** (0,90–1,40). Subito sopra questa, **Tensione Demografica** (1,40–2,00) segnala già un rischio precoce di saturazione. Un N\\* molto alto indica **Saturazione per Eccesso Demografico (PEEC)** (≥ 2,00): crescita demografica accelerata oltre la capacità di assorbimento istituzionale. Il faro istituzionale (+/n/-) non appare ancora qui: dipende dai dati dei National Transfer Accounts (NTA) che questo progetto non ha ancora — vedi [ainu.systems](https://ainu.systems) per il dettaglio completo della metodologia.",
        "fi": "**Miten N\\*:ää luetaan:** kyse ei ole \"mitä korkeampi, sitä parempi\" -pisteestä — vaan tasapainosta 5 vyöhykkeen välillä. Hyvin matala N\\* tarkoittaa **Narayama-romahdusta (PEC)** (< 0,71): liian vähän syntyvyyttä korvaamaan edellinen sukupolvi. Heti sen yläpuolella **kiihtyvä jännite** (0,71–0,90) merkitsee jo varhaista romahdusriskiä. Ihanne on asteikon keskellä, alueella nimeltä **itseään ylläpitävä tasapainopiste (PEA)** (0,90–1,40). Heti sen yläpuolella **väestöjännite** (1,40–2,00) merkitsee jo varhaista kyllästymisriskiä. Hyvin korkea N\\* tarkoittaa **väestöylijäämän kyllästymää (PEEC)** (≥ 2,00): väestönkasvu kiihtyy yli institutionaalisen vastaanottokyvyn. Institutionaalinen valo (+/n/-) ei näy vielä tässä: se riippuu National Transfer Accounts (NTA) -tiedoista, joita tällä projektilla ei vielä ole — katso [ainu.systems](https://ainu.systems) koko menetelmä.",
        "fr": "**Comment lire le N\\* :** ce n'est pas une note \"plus c'est haut, mieux c'est\" — c'est un équilibre sur 5 zones. Un N\\* très bas indique un **Effondrement de Narayama (PEC)** (< 0,71) : trop peu de naissances pour remplacer la génération qui lègue l'héritage. Juste au-dessus, la **Tension accélérée** (0,71–0,90) signale déjà un risque précoce d'effondrement. L'idéal se situe au milieu de l'échelle, une plage appelée **Point d'équilibre autosuffisant (PEA)** (0,90–1,40). Juste au-dessus, la **Tension démographique** (1,40–2,00) signale déjà un risque précoce de saturation. Un N\\* très élevé indique une **Saturation par excès démographique (PEEC)** (≥ 2,00) : croissance démographique accélérée au-delà de la capacité d'absorption institutionnelle. Le repère institutionnel (+/n/-) n'apparaît pas encore ici : il dépend des données des National Transfer Accounts (NTA), que ce projet n'a pas encore — voir [ainu.systems](https://ainu.systems) pour le détail complet de la méthodologie.",
        "zh": "**如何解读N\\*：** 这不是“越高越好”的分数，而是跨越5个区域的一种平衡。N\\*过低表示 **楢山崩溃(PEC)** (低于0.71)：出生人数过少，无法替代上一代人。紧邻其上的 **加速紧张** (0.71-0.90)已经是崩溃的早期预警信号。理想值位于量表中段，称为 **自我可持续均衡点(PEA)** (0.90-1.40)区间。紧邻其上的 **人口紧张** (1.40-2.00)已经是饱和的早期预警信号。N\\*过高表示 **人口过剩饱和(PEEC)** (2.00及以上)：人口增长速度超过了制度吸纳能力。制度信号灯（+/n/-）此处尚未显示：它依赖于本项目尚未获取的国民转移账户（NTA）数据 — 完整方法论请见[ainu.systems](https://ainu.systems)。",
    },
    "n_star_explicacao_curta": {
        "pt": "O N\\* posiciona os países entre dois extremos de desequilíbrio geracional: insuficiência de renovação e excesso de contingente. A faixa central representa equilíbrio sustentável.",
        "en": "N\\* positions countries between two extremes of generational imbalance: insufficient renewal and excess contingent. The central band represents sustainable equilibrium.",
        "es": "El N\\* posiciona a los países entre dos extremos de desequilibrio generacional: insuficiencia de renovación y exceso de contingente. La franja central representa equilibrio sostenible.",
        "ja": "N\\*は、世代的不均衡の2つの極端——更新不足と過剰な人口——の間に各国を位置づけます。中央帯は持続可能な均衡を表します。",
        "ko": "N\\*는 세대적 불균형의 두 극단—재생산 부족과 과잉 인구—사이에 각국을 위치시킵니다. 중앙 구간은 지속가능한 균형을 나타냅니다.",
        "it": "L'N\\* posiziona i paesi tra due estremi di squilibrio generazionale: insufficiente rinnovamento ed eccesso di contingente. La fascia centrale rappresenta l'equilibrio sostenibile.",
        "fi": "N\\* sijoittaa maat kahden sukupolvien välisen epätasapainon ääripään väliin: riittämätön uusiutuminen ja liiallinen väestömäärä. Keskikaista edustaa kestävää tasapainoa.",
        "fr": "Le N\\* positionne les pays entre deux extrêmes de déséquilibre générationnel : renouvellement insuffisant et excès de contingent. La bande centrale représente l'équilibre durable.",
        "zh": "N\\*将各国定位在世代失衡的两个极端之间：更新不足与人口过剩。中间地带代表可持续平衡。",
    },
    "como_ler_nstar_expander_label": {
        "pt": "Como ler o N\\* — detalhamento por zona", "en": "How to read N\\* — zone-by-zone detail",
        "es": "Cómo leer el N\\* — detalle por zona", "ja": "N\\*の読み方 — ゾーン別詳細",
        "ko": "N\\* 읽는 법 — 구역별 상세", "it": "Come leggere l'N\\* — dettaglio per zona",
        "fi": "Miten N\\*:ää luetaan — vyöhykekohtainen erittely", "fr": "Comment lire le N\\* — détail par zone",
        "zh": "如何解读N\\* — 各区域详情",
    },
    "como_calculamos_expander_label": {
        "pt": "Como as projeções são calculadas", "en": "How the projections are calculated",
        "es": "Cómo se calculan las proyecciones", "ja": "予測の計算方法",
        "ko": "예측 계산 방법", "it": "Come vengono calcolate le proiezioni",
        "fi": "Miten ennusteet lasketaan", "fr": "Comment les projections sont calculées",
        "zh": "预测如何计算",
    },
    "projecoes_resumo_curto": {
        "pt": "As projeções comparam três valores: população atual, população em 2074 pela tendência da ONU e população em 2074 no cenário proposto de convergência da fecundidade. Não constituem previsão.",
        "en": "The projections compare three values: current population, 2074 population under the UN's trend, and 2074 population under the proposed fertility-convergence scenario. They are not a forecast.",
        "es": "Las proyecciones comparan tres valores: población actual, población en 2074 según la tendencia de la ONU y población en 2074 en el escenario propuesto de convergencia de la fecundidad. No constituyen una previsión.",
        "ja": "予測は3つの値を比較します：現在の人口、国連の傾向に基づく2074年の人口、そして提案された出生力収束シナリオに基づく2074年の人口。これは予測ではありません。",
        "ko": "예측은 세 가지 값을 비교합니다: 현재 인구, 유엔 추세에 따른 2074년 인구, 그리고 제안된 출산력 수렴 시나리오에 따른 2074년 인구. 이는 예측이 아닙니다.",
        "it": "Le proiezioni confrontano tre valori: popolazione attuale, popolazione nel 2074 secondo la tendenza dell'ONU e popolazione nel 2074 nello scenario proposto di convergenza della fecondità. Non costituiscono una previsione.",
        "fi": "Ennusteet vertaavat kolmea arvoa: nykyistä väestöä, vuoden 2074 väestöä YK:n trendin mukaan ja vuoden 2074 väestöä ehdotetussa hedelmällisyyden lähentymisskenaariossa. Ne eivät ole ennuste.",
        "fr": "Les projections comparent trois valeurs : population actuelle, population en 2074 selon la tendance de l'ONU, et population en 2074 dans le scénario proposé de convergence de la fécondité. Elles ne constituent pas une prévision.",
        "zh": "预测比较三个数值：当前人口、按联合国趋势计算的2074年人口，以及在拟议生育率收敛情景下的2074年人口。这些并非预测。",
    },
    "atual_label": {
        "pt": "Atual", "en": "Current", "es": "Actual", "ja": "現在",
        "ko": "현재", "it": "Attuale", "fi": "Nykyinen", "fr": "Actuelle", "zh": "当前",
    },
    "tendencia_label_curto": {
        "pt": "tendência", "en": "trend", "es": "tendencia", "ja": "傾向",
        "ko": "추세", "it": "tendenza", "fi": "trendi", "fr": "tendance", "zh": "趋势",
    },
    "cenario_label_curto": {
        "pt": "cenário", "en": "scenario", "es": "escenario", "ja": "シナリオ",
        "ko": "시나리오", "it": "scenario", "fi": "skenaario", "fr": "scénario", "zh": "情景",
    },
    "exemplo_pedagogico_tag": {
        "pt": "exemplo", "en": "example", "es": "ejemplo", "ja": "例",
        "ko": "예시", "it": "esempio", "fi": "esimerkki", "fr": "exemple", "zh": "示例",
    },
    "narayama_warning_sem_dado": {
        "pt": "Nenhum dado encontrado em `data/processed/n_index_2024.csv`. Este arquivo ainda não foi gerado pelo pipeline de cálculo (Fase 2).",
        "en": "No data found in `data/processed/n_index_2024.csv`. This file hasn't been generated by the calculation pipeline yet (Phase 2).",
        "es": "No se encontraron datos en `data/processed/n_index_2024.csv`. Este archivo aún no ha sido generado por el pipeline de cálculo (Fase 2).",
        "ja": "`data/processed/n_index_2024.csv` にデータが見つかりません。この計算パイプライン（フェーズ2）はまだ生成されていません。",
        "ko": "`data/processed/n_index_2024.csv`에서 데이터를 찾을 수 없습니다. 이 파일은 아직 계산 파이프라인(2단계)에서 생성되지 않았습니다.",
        "it": "Nessun dato trovato in `data/processed/n_index_2024.csv`. Questo file non è ancora stato generato dalla pipeline di calcolo (Fase 2).",
        "fi": "Tietoja ei löytynyt tiedostosta `data/processed/n_index_2024.csv`. Laskentaputki (vaihe 2) ei ole vielä luonut tätä tiedostoa.",
        "fr": "Aucune donnée trouvée dans `data/processed/n_index_2024.csv`. Ce fichier n'a pas encore été généré par le pipeline de calcul (Phase 2).",
        "zh": "在`data/processed/n_index_2024.csv`中未找到数据。计算流水线（第2阶段）尚未生成此文件。",
    },
    "narayama_caption_grade": {
        "pt": "Grade dos 12 países por zona do Índice Narayama (Saturação/PEEC → Colapso/PEC), ordenados por população atual dentro de cada zona; três deles (marcados \"exemplo\") entram para cobrir as 5 zonas. Farol institucional aparece como lacuna (`s/d`) — mesma explicação do quadro acima.",
        "en": "Grid of the 12 countries by Narayama Index zone (Population Excess/PEEC → Collapse/PEC), ordered by current population within each zone; three of them (marked \"example\") are included to cover all 5 zones. The institutional beacon shows as a gap (`n/a`) — same explanation as the box above.",
        "es": "Cuadrícula de los 12 países por zona del Índice Narayama (Saturación/PEEC → Colapso/PEC), ordenados por población actual dentro de cada zona; tres de ellos (marcados \"ejemplo\") se incluyen para cubrir las 5 zonas. El farol institucional aparece como laguna (`s/d`) — misma explicación del cuadro anterior.",
        "ja": "ナラヤマ指数のゾーン別（人口過剰/PEEC → 崩壊/PEC）に12か国を並べたグリッドで、各ゾーン内は現在の人口順です。うち3か国（「例」と表示）は5つのゾーンすべてを示すために含めています。制度的ビーコンは欠落（N/A）として表示されます — 上記ボックスと同じ説明です。",
        "ko": "나라야마 지수 구역별(과잉 인구/PEEC → 붕괴/PEC)로 정리한 12개국 그리드이며, 각 구역 내에서는 현재 인구순으로 정렬됩니다. 이 중 3개국(\"예시\" 표시)은 5개 구역을 모두 보여 주기 위해 포함했습니다. 제도적 신호등은 공백(N/A)으로 표시됩니다 — 위 상자와 동일한 설명입니다.",
        "it": "Griglia degli 12 paesi per zona dell'Indice Narayama (Saturazione/PEEC → Collasso/PEC), ordinati per popolazione attuale all'interno di ogni zona; tre di essi (contrassegnati \"esempio\") sono inclusi per coprire tutte le 5 zone. Il faro istituzionale appare come lacuna (`n/d`) — stessa spiegazione del riquadro sopra.",
        "fi": "12 maan ruudukko Narayama-indeksin vyöhykkeen mukaan (väestöylijäämä/PEEC → romahdus/PEC), maat järjestetty nykyisen väestön mukaan kussakin vyöhykkeessä; kolme niistä (merkitty \"esimerkki\") on mukana kattamaan kaikki 5 vyöhykettä. Institutionaalinen valo näkyy aukkona (N/A) — sama selitys kuin yllä olevassa ruudussa.",
        "fr": "Grille des 12 pays par zone de l'indice de Narayama (Excès démographique/PEEC → Effondrement/PEC), classés par population actuelle au sein de chaque zone ; trois d'entre eux (marqués « exemple ») figurent pour couvrir les 5 zones. Le repère institutionnel apparaît comme une lacune (`n/d`) — même explication que l'encadré ci-dessus.",
        "zh": "按楢山指数区域（人口过剩/PEEC → 崩溃/PEC）排列的12个国家网格，各区域内按当前人口排序；其中三个国家（标注“示例”）用于覆盖全部5个区域。制度信号灯显示为空缺（N/A）——说明同上方信息框。",
    },
    # legenda do mapa de narayama.live/tabela-geracional/ (33 países); narayama_caption_grade é a da grade do aplicativo
    "tabela_geracional_caption_mapa": {
        "pt": "Mapa dos 33 países do AINU, coloridos pela zona do Índice de Narayama; os demais países aparecem só com a sigla. Farol institucional aparece como lacuna (`s/d`) — mesma explicação do quadro acima.",
        "en": "Map of the 33 AINU countries, colored by Narayama Index zone; the other countries show only their code. The institutional beacon shows as a gap (`n/a`) — same explanation as the box above.",
        "es": "Mapa de los 33 países de AINU, coloreados según la zona del Índice Narayama; los demás países aparecen solo con la sigla. El farol institucional aparece como laguna (`s/d`) — misma explicación del cuadro anterior.",
        "ja": "AINUの33か国を、ナラヤマ指数のゾーン別に色分けした地図です。その他の国は国コードのみを表示しています。制度的ビーコンは欠落（N/A）として表示されます — 上記ボックスと同じ説明です。",
        "ko": "나라야마 지수 구역별로 색을 입힌 AINU 33개국 지도입니다. 그 밖의 국가는 국가 코드만 표시됩니다. 제도적 신호등은 공백(N/A)으로 표시됩니다 — 위 상자와 동일한 설명입니다.",
        "it": "Mappa dei 33 paesi di AINU, colorati in base alla zona dell'Indice Narayama; gli altri paesi compaiono solo con la sigla. Il faro istituzionale appare come lacuna (`n/d`) — stessa spiegazione del riquadro sopra.",
        "fi": "AINUn 33 maan kartta, väritetty Narayama-indeksin vyöhykkeen mukaan; muista maista näytetään vain maakoodi. Institutionaalinen valo näkyy aukkona (N/A) — sama selitys kuin yllä olevassa ruudussa.",
        "fr": "Carte des 33 pays d'AINU, colorés selon la zone de l'indice de Narayama ; les autres pays n'apparaissent qu'avec leur sigle. Le repère institutionnel apparaît comme une lacune (`n/d`) — même explication que l'encadré ci-dessus.",
        "zh": "AINU 33个国家的地图，按楢山指数区域着色；其他国家仅显示代码。制度信号灯显示为空缺（N/A）——说明同上方信息框。",
    },
    "farol_provisorio_caption": {
        "pt": "O farol institucional (+/n/−) usa o Fator_Alocativo = C(0-25)/C(65+): consumo total (público e privado) por idade do NTA, ponderado pela população, nas faixas de 0 a 25 anos e de 65 anos ou mais; + acima de 1,10 e − abaixo de 0,90. Calculado para os 25 países com perfil de consumo NTA; os outros 8 ficam como `s/d` — lacuna documentada, não um valor estimado.",
        "en": "The institutional beacon (+/n/−) uses Fator_Alocativo = C(0-25)/C(65+): total consumption (public and private) by age from the NTA, weighted by population, for ages 0 to 25 and 65 and over; + above 1.10 and − below 0.90. Computed for the 25 countries with an NTA consumption profile; the other 8 remain `n/a` — a documented gap, not an estimated value.",
        "es": "El farol institucional (+/n/−) usa el Fator_Alocativo = C(0-25)/C(65+): consumo total (público y privado) por edad del NTA, ponderado por la población, de 0 a 25 años y de 65 años o más; + por encima de 1,10 y − por debajo de 0,90. Calculado para los 25 países con perfil de consumo NTA; los otros 8 quedan como `s/d` — laguna documentada, no un valor estimado.",
        "ja": "制度的ビーコン（+/n/−）はFator_Alocativo = C(0-25)/C(65+)を使用します。これはNTAの年齢別総消費（公的・民間）を人口で加重し、0〜25歳と65歳以上で合計した比で、1.10超が+、0.90未満が−です。NTAの消費プロファイルがある25か国について算出し、残りの8か国はN/Aのままです — これは推定値ではなく、記録された空白です。",
        "ko": "제도적 신호등(+/n/−)은 Fator_Alocativo = C(0-25)/C(65+)를 사용합니다. NTA의 연령별 총소비(공공 및 민간)를 인구로 가중해 0~25세와 65세 이상으로 합한 비율이며, 1.10 초과는 +, 0.90 미만은 −입니다. NTA 소비 프로파일이 있는 25개국에 대해 계산했고, 나머지 8개국은 N/A로 남습니다 — 이는 추정값이 아니라 기록된 공백입니다.",
        "it": "Il faro istituzionale (+/n/−) usa il Fator_Alocativo = C(0-25)/C(65+): consumo totale (pubblico e privato) per età del NTA, ponderato per la popolazione, per le fasce da 0 a 25 anni e da 65 anni in su; + sopra 1,10 e − sotto 0,90. Calcolato per i 25 paesi con un profilo di consumo NTA; gli altri 8 restano `n/d` — lacuna documentata, non un valore stimato.",
        "fi": "Institutionaalinen valo (+/n/−) käyttää arvoa Fator_Alocativo = C(0-25)/C(65+): NTA:n ikäkohtainen kokonaiskulutus (julkinen ja yksityinen) väestöllä painotettuna ikäryhmille 0–25 ja 65 ja yli; + yli 1,10 ja − alle 0,90. Laskettu 25 maalle, joilla on NTA-kulutusprofiili; muut 8 pysyvät merkinnällä N/A — dokumentoitu aukko, ei arvioitu arvo.",
        "fr": "Le repère institutionnel (+/n/−) utilise le Fator_Alocativo = C(0-25)/C(65+) : consommation totale (publique et privée) par âge du NTA, pondérée par la population, pour les tranches de 0 à 25 ans et de 65 ans et plus ; + au-dessus de 1,10 et − en dessous de 0,90. Calculé pour les 25 pays dotés d'un profil de consommation NTA ; les 8 autres restent `n/d` — lacune documentée, pas une valeur estimée.",
        "zh": "制度信号灯（+/n/−）使用Fator_Alocativo = C(0-25)/C(65+)：NTA按年龄划分的总消费（公共与私人），按人口加权，分别汇总0至25岁和65岁及以上；高于1.10为+，低于0.90为−。已为拥有NTA消费概况的25个国家计算；其余8个国家仍标为N/A——这是记录在案的空缺，而非估计值。",
    },
    "caption_arrow_narayama": {
        "pt": "**A seta compara dois cenários no mesmo ano (2074), não hoje vs. futuro**: P_tendência → P_eq. **P_tendência**: população em 2074 se a fecundidade real de cada país seguir sem mudança (dado real UN WPP 2024, variante \"Zero migration\"). **P_eq**: população em 2074 num cenário PROPOSTO em que o país converge linearmente até TFR=2,1 ao longo de 25 anos (2024-2049) e mantém essa taxa por mais 25 anos (2049-2074) — sempre com migração zerada. Comparar as duas no mesmo ano isola o efeito da recuperação de fecundidade da simples inércia etária (que sozinha já pode fazer a população crescer por décadas, mesmo sem mudança nenhuma — caso do Brasil). **Não é uma previsão nem um dado direto da ONU**: os nascimentos usados na simulação de P_eq são reais, só escalados pela razão entre a TFR proposta e a TFR real projetada pela ONU, ano a ano — óbitos ficam com o valor real. Simplificação documentada, não um modelo de coorte por idade. Ver [ainu.systems](https://ainu.systems) para o detalhamento completo.",
        "en": "**The arrow compares two scenarios in the same year (2074), not today vs. the future**: P_tendência → P_eq. **P_tendência**: population in 2074 if each country's real fertility continues unchanged (real UN WPP 2024 data, \"Zero migration\" variant). **P_eq**: population in 2074 under a PROPOSED scenario where the country converges linearly to TFR=2.1 over 25 years (2024-2049) and holds that rate for 25 more years (2049-2074) — always with zero migration. Comparing both in the same year isolates the effect of fertility recovery from plain age inertia (which alone can already make a population grow for decades, even with no change at all — Brazil's case). **This is not a forecast nor direct UN data**: the births used in the P_eq simulation are real, only scaled by the ratio between the proposed TFR and the UN's real projected TFR, year by year — deaths keep their real value. A documented simplification, not an age-cohort model. See [ainu.systems](https://ainu.systems) for the full detail.",
        "es": "**La flecha compara dos escenarios en el mismo año (2074), no hoy vs. futuro**: P_tendencia → P_eq. **P_tendencia**: población en 2074 si la fecundidad real de cada país continúa sin cambios (dato real UN WPP 2024, variante \"Zero migration\"). **P_eq**: población en 2074 bajo un escenario PROPUESTO en que el país converge linealmente hasta TFR=2,1 a lo largo de 25 años (2024-2049) y mantiene esa tasa por 25 años más (2049-2074) — siempre con migración cero. Comparar ambas en el mismo año aísla el efecto de la recuperación de fecundidad de la simple inercia etaria (que por sí sola ya puede hacer crecer la población por décadas, aun sin cambio alguno — caso de Brasil). **No es una previsión ni un dato directo de la ONU**: los nacimientos usados en la simulación de P_eq son reales, solo escalados por la razón entre la TFR propuesta y la TFR real proyectada por la ONU, año a año — las defunciones mantienen el valor real. Simplificación documentada, no un modelo de cohorte por edad. Ver [ainu.systems](https://ainu.systems) para el detalle completo.",
        "ja": "**この矢印は同じ年（2074年）の2つのシナリオを比較するもので、今日対未来ではありません**：P_tendência → P_eq。**P_tendência**：各国の実際の出生力が変わらず続いた場合の2074年の人口（実際のUN WPP 2024データ、「Zero migration」バリアント）。**P_eq**：その国が25年間（2024-2049年）でTFR=2.1に線形収束し、その後さらに25年間（2049-2074年）そのTFRを維持するという、提案されたシナリオでの2074年の人口 — 常に移民ゼロ。同じ年で両者を比較することで、出生力回復の効果を単なる年齢構成の慣性（それだけでも何十年も人口を増加させうる — ブラジルの例）から切り離せます。**これは予測でも国連の直接データでもありません**：P_eqのシミュレーションに使われる出生数は実データで、提案TFRと国連の実際の予測TFRとの比率で年ごとに調整されているだけです — 死亡数は実際の値のままです。文書化された簡略化であり、年齢コーホートモデルではありません。詳細は[ainu.systems](https://ainu.systems)をご覧ください。",
        "ko": "**화살표는 오늘 대 미래가 아니라 같은 해(2074년)의 두 시나리오를 비교합니다**: P_tendência → P_eq. **P_tendência**: 각국의 실제 출산력이 변화 없이 지속될 경우 2074년의 인구(UN WPP 2024 실제 데이터, \"Zero migration\" 변형). **P_eq**: 해당 국가가 25년(2024-2049)에 걸쳐 TFR=2.1로 선형 수렴하고 이후 25년(2049-2074) 더 그 비율을 유지한다는 제안된 시나리오에서의 2074년 인구 — 항상 이주는 0으로 가정. 같은 해에 두 값을 비교하면 출산력 회복의 효과를 단순한 연령 관성(이것만으로도 아무 변화 없이 수십 년간 인구가 증가할 수 있음 — 브라질 사례)에서 분리할 수 있습니다. **이것은 예측도 유엔의 직접 데이터도 아닙니다**: P_eq 시뮬레이션에 사용된 출생아 수는 실제이며, 제안된 TFR과 유엔이 실제로 예측한 TFR의 비율로 매년 조정될 뿐입니다 — 사망자 수는 실제 값을 유지합니다. 문서화된 단순화이며 연령 코호트 모델이 아닙니다. 전체 내용은 [ainu.systems](https://ainu.systems)를 참고하세요.",
        "it": "**La freccia confronta due scenari nello stesso anno (2074), non oggi vs. futuro**: P_tendencia → P_eq. **P_tendencia**: popolazione nel 2074 se la fecondità reale di ogni paese continuasse invariata (dato reale UN WPP 2024, variante \"Zero migration\"). **P_eq**: popolazione nel 2074 in uno scenario PROPOSTO in cui il paese converge linearmente a TFR=2,1 nell'arco di 25 anni (2024-2049) e mantiene quel tasso per altri 25 anni (2049-2074) — sempre con migrazione zero. Confrontare i due nello stesso anno isola l'effetto del recupero della fecondità dalla semplice inerzia anagrafica (che da sola può già far crescere la popolazione per decenni, anche senza alcun cambiamento — caso del Brasile). **Non è una previsione né un dato diretto dell'ONU**: le nascite usate nella simulazione di P_eq sono reali, solo scalate dal rapporto tra la TFR proposta e la TFR reale proiettata dall'ONU, anno per anno — i decessi mantengono il valore reale. Semplificazione documentata, non un modello di coorte per età. Vedi [ainu.systems](https://ainu.systems) per il dettaglio completo.",
        "fi": "**Nuoli vertaa kahta skenaariota samana vuonna (2074), ei tätä päivää tulevaisuuteen**: P_tendencia → P_eq. **P_tendencia**: väestö vuonna 2074, jos kunkin maan todellinen hedelmällisyys jatkuu muuttumattomana (todellinen UN WPP 2024 -data, \"Zero migration\" -variantti). **P_eq**: väestö vuonna 2074 EHDOTETUSSA skenaariossa, jossa maa lähestyy lineaarisesti TFR=2,1:tä 25 vuoden aikana (2024-2049) ja pitää sen tason vielä 25 vuotta (2049-2074) — aina nollamuutolla. Kummankin vertaaminen samana vuonna erottaa hedelmällisyyden elpymisen vaikutuksen pelkästä ikärakenteen hitaudesta (joka yksinään voi jo kasvattaa väestöä vuosikymmeniä ilman mitään muutosta — Brasilian tapaus). **Tämä ei ole ennuste eikä suora YK-data**: P_eq-simulaatiossa käytetyt syntyvyysluvut ovat todellisia, vain skaalattu ehdotetun ja YK:n todella ennustaman TFR:n suhteella vuosittain — kuolleisuus säilyy todellisena. Dokumentoitu yksinkertaistus, ei ikäkohorttimalli. Katso [ainu.systems](https://ainu.systems) täydet tiedot.",
        "fr": "**La flèche compare deux scénarios la même année (2074), pas aujourd'hui contre le futur** : P_tendencia → P_eq. **P_tendencia** : population en 2074 si la fécondité réelle de chaque pays se poursuit sans changement (donnée réelle UN WPP 2024, variante \"Zero migration\"). **P_eq** : population en 2074 dans un scénario PROPOSÉ où le pays converge linéairement vers un TFR=2,1 sur 25 ans (2024-2049) puis maintient ce taux 25 années de plus (2049-2074) — toujours avec migration nulle. Comparer les deux la même année isole l'effet du redressement de la fécondité de la simple inertie d'âge (qui à elle seule peut déjà faire croître la population pendant des décennies, même sans aucun changement — cas du Brésil). **Ce n'est ni une prévision ni une donnée directe de l'ONU** : les naissances utilisées dans la simulation de P_eq sont réelles, seulement mises à l'échelle par le rapport entre le TFR proposé et le TFR réel projeté par l'ONU, année par année — les décès conservent leur valeur réelle. Simplification documentée, pas un modèle de cohorte par âge. Voir [ainu.systems](https://ainu.systems) pour le détail complet.",
        "zh": "**箭头比较的是同一年（2074年）的两种情景，而非今天与未来的对比**：P_tendência → P_eq。**P_tendência**：如果各国实际生育率保持不变，2074年的人口（联合国UN WPP 2024真实数据，\"Zero migration\"情景）。**P_eq**：在一个提议情景下2074年的人口——该国在25年内（2024-2049年）线性收敛至TFR=2.1，并在此后25年（2049-2074年）保持该水平——始终假设零迁移。在同一年比较两者，可以将生育率恢复的效果与单纯的年龄结构惯性（仅凭这一点就可能让人口在几十年内持续增长，即使毫无变化——巴西即是如此）区分开。**这不是预测，也不是联合国的直接数据**：P_eq模拟中使用的出生人数是真实的，只是按提议TFR与联合国实际预测TFR的比率逐年调整——死亡人数保持真实值。这是一种有文档记录的简化，而非按年龄分组的队列模型。完整细节见[ainu.systems](https://ainu.systems)。",
    },
    "footer_narayama": {
        "pt": "**Dados**: UN World Population Prospects  \n**Metodologia**: Tese Independente \"Do Dilema de Narayama ao Oikoceno Civilizacional\" V1_1  \n**Análise detalhada**: [ainu.systems](https://ainu.systems)",
        "en": "**Data**: UN World Population Prospects  \n**Methodology**: Independent Thesis \"From Narayama's Dilemma to the Civilizational Oikocene\" V1_1  \n**Detailed analysis**: [ainu.systems](https://ainu.systems)",
        "es": "**Datos**: UN World Population Prospects  \n**Metodología**: Tesis Independiente \"Del Dilema de Narayama al Oikoceno Civilizacional\" V1_1  \n**Análisis detallado**: [ainu.systems](https://ainu.systems)",
        "ja": "**データ**: UN World Population Prospects  \n**方法論**: 独立研究『ナラヤマのジレンマから文明的オイコセーンへ』V1_1  \n**詳細分析**: [ainu.systems](https://ainu.systems)",
        "ko": "**데이터**: UN World Population Prospects  \n**방법론**: 독립 논문 『나라야마의 딜레마에서 문명적 오이코세까지』 V1_1  \n**상세 분석**: [ainu.systems](https://ainu.systems)",
        "it": "**Dati**: UN World Population Prospects  \n**Metodologia**: Tesi Indipendente \"Dal Dilemma di Narayama all'Oikocene Civilizzazionale\" V1_1  \n**Analisi dettagliata**: [ainu.systems](https://ainu.systems)",
        "fi": "**Data**: UN World Population Prospects  \n**Menetelmä**: Itsenäinen tutkimus \"Narayaman dilemmasta sivilisaation Oikoseeniin\" V1_1  \n**Yksityiskohtainen analyysi**: [ainu.systems](https://ainu.systems)",
        "fr": "**Données** : UN World Population Prospects  \n**Méthodologie** : Thèse Indépendante \"Du Dilemme de Narayama à l'Oïcocène Civilisationnel\" V1_1  \n**Analyse détaillée** : [ainu.systems](https://ainu.systems)",
        "zh": "**数据**：UN World Population Prospects  \n**方法论**：独立论文《从楢山难题到文明世的宜居纪》V1_1  \n**详细分析**：[ainu.systems](https://ainu.systems)",
    },

    # --- ainu.systems ------------------------------------------------------
    "ainu_subtitulo": {
        "pt": "Plataforma restrita a pesquisadores e formuladores de política",
        "en": "Platform restricted to researchers and policymakers",
        "es": "Plataforma restringida a investigadores y formuladores de políticas",
        "ja": "研究者および政策立案者限定プラットフォーム",
        "ko": "연구자 및 정책 입안자 전용 플랫폼",
        "it": "Piattaforma riservata a ricercatori e responsabili politici",
        "fi": "Alusta rajattu tutkijoille ja päättäjille",
        "fr": "Plateforme réservée aux chercheurs et décideurs politiques",
        "zh": "面向研究人员与政策制定者的限制访问平台",
    },
    "ainu_intro": {
        "pt": "Cálculos detalhados do Índice de Narayama Sistêmico (N\\*) para os 33 países da amostra, com base em pesquisa independente \"Do Dilema de Narayama ao Oikoceno Civilizacional\" (V1_1). Para a visão pública e simplificada, veja [narayama.live](https://narayama.live).",
        "en": "Detailed calculations of the Systemic Narayama Index (N\\*) for the 33 countries in the sample, based on independent research \"From Narayama's Dilemma to the Civilizational Oikocene\" (V1_1). For the public, simplified view, see [narayama.live](https://narayama.live).",
        "es": "Cálculos detallados del Índice de Narayama Sistémico (N\\*) para los 33 países de la muestra, según la investigación independiente \"Del Dilema de Narayama al Oikoceno Civilizacional\" (V1_1). Para la vista pública y simplificada, vea [narayama.live](https://narayama.live).",
        "ja": "独立研究『ナラヤマのジレンマから文明的オイコセーンへ』（V1_1）に基づく、サンプル33か国のシステミック・ナラヤマ指数（N\\*）の詳細な計算です。公開・簡易版は[narayama.live](https://narayama.live)をご覧ください。",
        "ko": "독립 연구 『나라야마의 딜레마에서 문명적 오이코세까지』(V1_1)를 바탕으로 한 표본 33개국의 체계적 나라야마 지수(N\\*) 상세 계산입니다. 공개용 간략 버전은 [narayama.live](https://narayama.live)를 참고하세요.",
        "it": "Calcoli dettagliati dell'Indice di Narayama Sistemico (N\\*) per i 33 paesi del campione, sulla base di una ricerca indipendente \"Dal Dilemma di Narayama all'Oikocene Civilizzazionale\" (V1_1). Per la vista pubblica e semplificata, vedi [narayama.live](https://narayama.live).",
        "fi": "Yksityiskohtaiset laskelmat systeemisestä Narayama-indeksistä (N\\*) otoksen 33 maalle, perustuen itsenäiseen tutkimukseen \"Narayaman dilemmasta sivilisaation Oikoseeniin\" (V1_1). Julkista, yksinkertaistettua näkymää varten katso [narayama.live](https://narayama.live).",
        "fr": "Calculs détaillés de l'indice de Narayama systémique (N\\*) pour les 33 pays de l'échantillon, d'après une recherche indépendante \"Du Dilemme de Narayama à l'Oïcocène Civilisationnel\" (V1_1). Pour la vue publique simplifiée, voir [narayama.live](https://narayama.live).",
        "zh": "基于独立研究《从楢山难题到文明世的宜居纪》(V1_1)，对样本中33个国家的系统性楢山指数（N\\*）进行详细计算。公开简化版请见[narayama.live](https://narayama.live)。",
    },
    "auth_nao_configurada": {
        "pt": "Autenticação não configurada nesta instância (Fase 1 — placeholder). Defina a variável de ambiente `AINU_SYSTEMS_PASSWORD` para restringir o acesso.",
        "en": "Authentication not configured on this instance (Phase 1 — placeholder). Set the `AINU_SYSTEMS_PASSWORD` environment variable to restrict access.",
        "es": "Autenticación no configurada en esta instancia (Fase 1 — provisional). Defina la variable de entorno `AINU_SYSTEMS_PASSWORD` para restringir el acceso.",
        "ja": "このインスタンスでは認証が設定されていません（フェーズ1・プレースホルダー）。アクセスを制限するには環境変数`AINU_SYSTEMS_PASSWORD`を設定してください。",
        "ko": "이 인스턴스에는 인증이 설정되어 있지 않습니다(1단계 — 임시). 접근을 제한하려면 환경 변수 `AINU_SYSTEMS_PASSWORD`를 설정하세요.",
        "it": "Autenticazione non configurata in questa istanza (Fase 1 — segnaposto). Imposta la variabile d'ambiente `AINU_SYSTEMS_PASSWORD` per limitare l'accesso.",
        "fi": "Todennusta ei ole määritetty tässä instanssissa (vaihe 1 — paikkamerkki). Aseta ympäristömuuttuja `AINU_SYSTEMS_PASSWORD` rajoittaaksesi pääsyä.",
        "fr": "Authentification non configurée sur cette instance (Phase 1 — provisoire). Définissez la variable d'environnement `AINU_SYSTEMS_PASSWORD` pour restreindre l'accès.",
        "zh": "此实例尚未配置身份验证（第1阶段——占位）。请设置环境变量`AINU_SYSTEMS_PASSWORD`以限制访问。",
    },
    "senha_prompt": {
        "pt": "Senha de acesso (ainu.systems)", "en": "Access password (ainu.systems)",
        "es": "Contraseña de acceso (ainu.systems)", "ja": "アクセスパスワード（ainu.systems）",
        "ko": "접근 비밀번호 (ainu.systems)", "it": "Password di accesso (ainu.systems)",
        "fi": "Pääsysalasana (ainu.systems)", "fr": "Mot de passe d'accès (ainu.systems)",
        "zh": "访问密码（ainu.systems）",
    },
    "senha_incorreta": {
        "pt": "Senha incorreta.", "en": "Incorrect password.", "es": "Contraseña incorrecta.",
        "ja": "パスワードが正しくありません。", "ko": "비밀번호가 올바르지 않습니다.",
        "it": "Password errata.", "fi": "Väärä salasana.", "fr": "Mot de passe incorrect.",
        "zh": "密码错误。",
    },
    "ainu_warning_sem_dado": {
        "pt": "Nenhum dado encontrado em `data/processed/n_index_2024.csv`. Este arquivo ainda não foi gerado pelo pipeline de cálculo (Fase 2). As seções abaixo aparecem vazias até que os dados existam.",
        "en": "No data found in `data/processed/n_index_2024.csv`. This file hasn't been generated by the calculation pipeline yet (Phase 2). The sections below appear empty until the data exists.",
        "es": "No se encontraron datos en `data/processed/n_index_2024.csv`. Este archivo aún no ha sido generado por el pipeline de cálculo (Fase 2). Las secciones de abajo aparecen vacías hasta que existan los datos.",
        "ja": "`data/processed/n_index_2024.csv` にデータが見つかりません。この計算パイプライン（フェーズ2）はまだ生成されていません。データが存在するまで、以下のセクションは空のまま表示されます。",
        "ko": "`data/processed/n_index_2024.csv`에서 데이터를 찾을 수 없습니다. 이 파일은 아직 계산 파이프라인(2단계)에서 생성되지 않았습니다. 데이터가 존재할 때까지 아래 섹션은 비어 있게 표시됩니다.",
        "it": "Nessun dato trovato in `data/processed/n_index_2024.csv`. Questo file non è ancora stato generato dalla pipeline di calcolo (Fase 2). Le sezioni sottostanti appaiono vuote finché i dati non esistono.",
        "fi": "Tietoja ei löytynyt tiedostosta `data/processed/n_index_2024.csv`. Laskentaputki (vaihe 2) ei ole vielä luonut tätä tiedostoa. Alla olevat osiot näkyvät tyhjinä, kunnes data on olemassa.",
        "fr": "Aucune donnée trouvée dans `data/processed/n_index_2024.csv`. Ce fichier n'a pas encore été généré par le pipeline de calcul (Phase 2). Les sections ci-dessous apparaissent vides tant que les données n'existent pas.",
        "zh": "在`data/processed/n_index_2024.csv`中未找到数据。计算流水线（第2阶段）尚未生成此文件。数据生成之前，以下各部分将显示为空。",
    },
    "filtros_header": {
        "pt": "Filtros", "en": "Filters", "es": "Filtros", "ja": "フィルター", "ko": "필터",
        "it": "Filtri", "fi": "Suodattimet", "fr": "Filtres", "zh": "筛选条件",
    },
    "perfil_label": {
        "pt": "Perfil", "en": "Profile", "es": "Perfil", "ja": "プロファイル", "ko": "프로필",
        "it": "Profilo", "fi": "Profiili", "fr": "Profil", "zh": "类型",
    },
    "todos": {
        "pt": "Todos", "en": "All", "es": "Todos", "ja": "すべて", "ko": "전체",
        "it": "Tutti", "fi": "Kaikki", "fr": "Tous", "zh": "全部",
    },
    "regiao_label": {
        "pt": "Região", "en": "Region", "es": "Región", "ja": "地域", "ko": "지역",
        "it": "Regione", "fi": "Alue", "fr": "Région", "zh": "地区",
    },
    "todas": {
        "pt": "Todas", "en": "All", "es": "Todas", "ja": "すべて", "ko": "전체",
        "it": "Tutte", "fi": "Kaikki", "fr": "Toutes", "zh": "全部",
    },
    "buscar_pais_label": {
        "pt": "Buscar país", "en": "Search country", "es": "Buscar país", "ja": "国を検索",
        "ko": "국가 검색", "it": "Cerca paese", "fi": "Hae maata", "fr": "Rechercher un pays",
        "zh": "搜索国家",
    },
    "estatisticas_header": {
        "pt": "Estatísticas", "en": "Statistics", "es": "Estadísticas", "ja": "統計",
        "ko": "통계", "it": "Statistiche", "fi": "Tilastot", "fr": "Statistiques", "zh": "统计",
    },
    "paises_por_zona_label": {
        "pt": "**Países por zona de N\\*:**", "en": "**Countries by N\\* zone:**",
        "es": "**Países por zona de N\\*:**", "ja": "**N\\*ゾーン別の国数:**",
        "ko": "**N\\* 구역별 국가 수:**", "it": "**Paesi per zona di N\\*:**",
        "fi": "**Maat N\\*-vyöhykkeittäin:**", "fr": "**Pays par zone de N\\* :**",
        "zh": "**按N\\*区域划分的国家数：**",
    },
    "risco_peec_label": {
        "pt": "Risco PEEC (TFR > {limiar}): {valor}", "en": "PEEC risk (TFR > {limiar}): {valor}",
        "es": "Riesgo PEEC (TFR > {limiar}): {valor}", "ja": "PEECリスク（TFR > {limiar}）：{valor}",
        "ko": "PEEC 위험 (TFR > {limiar}): {valor}", "it": "Rischio PEEC (TFR > {limiar}): {valor}",
        "fi": "PEEC-riski (TFR > {limiar}): {valor}", "fr": "Risque PEEC (TFR > {limiar}) : {valor}",
        "zh": "PEEC风险（TFR > {limiar}）：{valor}",
    },
    "n_medio_perfil_label": {
        "pt": "**N\\* médio por perfil:**", "en": "**Average N\\* by profile:**",
        "es": "**N\\* promedio por perfil:**", "ja": "**プロファイル別平均N\\*:**",
        "ko": "**프로필별 평균 N\\*:**", "it": "**N\\* medio per profilo:**",
        "fi": "**Keskimääräinen N\\* profiileittain:**", "fr": "**N\\* moyen par profil :**",
        "zh": "**按类型划分的平均N\\*：**",
    },
    "fator_alocativo_medio_regiao_label": {
        "pt": "**Fator_Alocativo médio por região:**", "en": "**Average Fator_Alocativo by region:**",
        "es": "**Fator_Alocativo promedio por región:**", "ja": "**地域別平均Fator_Alocativo:**",
        "ko": "**지역별 평균 Fator_Alocativo:**", "it": "**Fator_Alocativo medio per regione:**",
        "fi": "**Keskimääräinen Fator_Alocativo alueittain:**", "fr": "**Fator_Alocativo moyen par région :**",
        "zh": "**按地区划分的平均Fator_Alocativo：**",
    },
    "sem_dados_carregados": {
        "pt": "Sem dados carregados.", "en": "No data loaded.", "es": "Sin datos cargados.",
        "ja": "データが読み込まれていません。", "ko": "로드된 데이터가 없습니다.",
        "it": "Nessun dato caricato.", "fi": "Ei ladattua dataa.", "fr": "Aucune donnée chargée.",
        "zh": "未加载数据。",
    },
    "tabela_principal_header": {
        "pt": "Tabela Principal — N\\* por País (2024)", "en": "Main Table — N\\* by Country (2024)",
        "es": "Tabla Principal — N\\* por País (2024)", "ja": "メインテーブル — 国別N\\*（2024年）",
        "ko": "메인 표 — 국가별 N\\* (2024)", "it": "Tabella Principale — N\\* per Paese (2024)",
        "fi": "Päätaulukko — N\\* maittain (2024)", "fr": "Tableau principal — N\\* par pays (2024)",
        "zh": "主表 — 各国N\\*（2024年）",
    },
    "tabela_principal_caption": {
        "pt": "N\\* = N\\*_Obs: raiz quadrada do N_Base calculado direto das fontes oficiais, sem ajustes contrafactuais (PQDF-N\\*, camada A; normalização por raiz quadrada). `N_Base` (valor demográfico observado) fica ao lado, para transparência. `NGII_Obs` é a razão demográfica observada, sem ajuste algum. `Farol`/`Fator_Aloc` (NTA(0-25)/NTA(65+)) já são reais para 25 dos 33 países, os com perfil NTA coletado; os outros 8 aparecem como \"Pendente (NTA)\". Detalhes em [docs/definitions.md](../../docs/definitions.md).",
        "en": "N\\* = N\\*_Obs: square root of the N_Base computed directly from official sources, with no counterfactual adjustments (PQDF-N\\*, layer A; square-root normalization). `N_Base` (observed demographic value) sits alongside it, for transparency. `NGII_Obs` is the observed demographic ratio, with no adjustment at all. `Farol`/`Fator_Aloc` (NTA(0-25)/NTA(65+)) are already real for 25 of the 33 countries, those with a collected NTA profile; the other 8 show as \"Pending (NTA)\". Details in [docs/definitions.md](../../docs/definitions.md).",
        "es": "N\\* = N\\*_Obs: raíz cuadrada del N_Base calculado directamente de las fuentes oficiales, sin ajustes contrafactuales (PQDF-N\\*, capa A; normalización por raíz cuadrada). `N_Base` (valor demográfico observado) queda al lado, por transparencia. `NGII_Obs` es la razón demográfica observada, sin ningún ajuste. `Farol`/`Fator_Aloc` (NTA(0-25)/NTA(65+)) ya son reales para 25 de los 33 países, los que tienen perfil NTA recopilado; los otros 8 aparecen como \"Pendiente (NTA)\". Detalles en [docs/definitions.md](../../docs/definitions.md).",
        "ja": "N\\* = N\\*_Obs：公的資料から直接算出し、反事実的な調整を行わないN_Baseの平方根（PQDF-N\\*、レイヤーA；平方根による正規化）。`N_Base`（観測された人口学的数値）は透明性のため隣に表示します。`NGII_Obs`は調整を一切行わない観測された人口比率です。`Farol`/`Fator_Aloc`（NTA(0-25)/NTA(65+)）は、NTAプロファイルが収集済みの33か国中25か国ではすでに実データです。残りの8か国は「保留（NTA）」と表示されます。詳細は[docs/definitions.md](../../docs/definitions.md)。",
        "ko": "N\\* = N\\*_Obs: 공식 자료에서 직접 산출하고 반사실적 조정을 하지 않은 N_Base의 제곱근(PQDF-N\\*, 층 A; 제곱근 정규화). `N_Base`(관측된 인구학적 값)는 투명성을 위해 옆에 표시합니다. `NGII_Obs`는 어떤 조정도 하지 않은 관측 인구 비율입니다. `Farol`/`Fator_Aloc`(NTA(0-25)/NTA(65+))는 NTA 프로파일이 수집된 33개국 중 25개국에서는 이미 실제 값입니다. 나머지 8개국은 \"보류(NTA)\"로 표시됩니다. 자세한 내용은 [docs/definitions.md](../../docs/definitions.md).",
        "it": "N\\* = N\\*_Obs: radice quadrata dell'N_Base calcolato direttamente dalle fonti ufficiali, senza aggiustamenti controfattuali (PQDF-N\\*, strato A; normalizzazione con radice quadrata). `N_Base` (valore demografico osservato) è accanto, per trasparenza. `NGII_Obs` è il rapporto demografico osservato, senza alcun aggiustamento. `Farol`/`Fator_Aloc` (NTA(0-25)/NTA(65+)) sono già reali per 25 dei 33 paesi, quelli con un profilo NTA raccolto; gli altri 8 appaiono come \"In sospeso (NTA)\". Dettagli in [docs/definitions.md](../../docs/definitions.md).",
        "fi": "N\\* = N\\*_Obs: suoraan virallisista lähteistä laskettu N_Base:n neliöjuuri ilman kontrafaktuaalisia oikaisuja (PQDF-N\\*, taso A; neliöjuurinormalisointi). `N_Base` (havaittu demografinen arvo) on vierellä läpinäkyvyyden vuoksi. `NGII_Obs` on havaittu demografinen suhdeluku ilman mitään oikaisua. `Farol`/`Fator_Aloc` (NTA(0-25)/NTA(65+)) ovat jo todellisia 25:lle 33 maasta, niille joilta NTA-profiili on kerätty; muut 8 näkyvät muodossa \"Odottaa (NTA)\". Lisätietoja: [docs/definitions.md](../../docs/definitions.md).",
        "fr": "N\\* = N\\*_Obs : racine carrée du N_Base calculé directement à partir des sources officielles, sans ajustements contrefactuels (PQDF-N\\*, couche A ; normalisation par racine carrée). `N_Base` (valeur démographique observée) figure à côté, par transparence. `NGII_Obs` est le ratio démographique observé, sans aucun ajustement. `Farol`/`Fator_Aloc` (NTA(0-25)/NTA(65+)) sont déjà réels pour 25 des 33 pays, ceux dotés d'un profil NTA collecté ; les 8 autres apparaissent comme « En attente (NTA) ». Détails dans [docs/definitions.md](../../docs/definitions.md).",
        "zh": "N\\* = N\\*_Obs：直接依据官方来源计算、不含反事实调整的N_Base的平方根（PQDF-N\\*，A层；平方根归一化）。`N_Base`（观测到的人口学数值）列在旁边以示透明。`NGII_Obs`是未作任何调整的观测人口比率。`Farol`/`Fator_Aloc`（NTA(0-25)/NTA(65+)）对33个国家中已收集NTA概况的25个国家已是真实数值；其余8个国家显示为“待定（NTA）”。详见[docs/definitions.md](../../docs/definitions.md)。",
    },
    "pendente_nta": {
        "pt": "Pendente (NTA)", "en": "Pending (NTA)", "es": "Pendiente (NTA)",
        "ja": "保留中（NTA）", "ko": "보류 중 (NTA)", "it": "In sospeso (NTA)",
        "fi": "Odottaa (NTA)", "fr": "En attente (NTA)", "zh": "待定（NTA）",
    },
    "col_farol": {
        "pt": "Farol", "en": "Beacon", "es": "Farol", "ja": "ビーコン", "ko": "신호등",
        "it": "Faro", "fi": "Valo", "fr": "Repère", "zh": "信号灯",
    },
    "nenhum_pais_filtro": {
        "pt": "Nenhum país corresponde aos filtros selecionados (ou não há dados carregados).",
        "en": "No country matches the selected filters (or no data is loaded).",
        "es": "Ningún país corresponde a los filtros seleccionados (o no hay datos cargados).",
        "ja": "選択したフィルターに一致する国がありません（またはデータが読み込まれていません）。",
        "ko": "선택한 필터에 해당하는 국가가 없습니다(또는 데이터가 로드되지 않았습니다).",
        "it": "Nessun paese corrisponde ai filtri selezionati (o non ci sono dati caricati).",
        "fi": "Yksikään maa ei vastaa valittuja suodattimia (tai dataa ei ole ladattu).",
        "fr": "Aucun pays ne correspond aux filtres sélectionnés (ou aucune donnée n'est chargée).",
        "zh": "没有国家符合所选筛选条件（或未加载数据）。",
    },
    "n_obs_nota_publica": {
        "pt": "Valores observados (N*_Obs), calculados das fontes oficiais sem ajustes. Zonas provisórias (teste F4).",
        "en": "Observed values (N*_Obs), computed from official sources with no adjustments. Zones are provisional (test F4).",
        "es": "Valores observados (N*_Obs), calculados de fuentes oficiales sin ajustes. Zonas provisionales (prueba F4).",
        "ja": "観測値（N*_Obs）で、公的資料から調整なしで算出しています。ゾーンは暫定です（テストF4）。",
        "ko": "관측값(N*_Obs)으로, 공식 자료에서 조정 없이 산출했습니다. 구간은 잠정적입니다(F4 검정).",
        "it": "Valori osservati (N*_Obs), calcolati da fonti ufficiali senza aggiustamenti. Zone provvisorie (test F4).",
        "fi": "Havaitut arvot (N*_Obs), laskettu virallisista lähteistä ilman oikaisuja. Vyöhykkeet ovat alustavia (testi F4).",
        "fr": "Valeurs observées (N*_Obs), calculées à partir de sources officielles sans ajustements. Zones provisoires (test F4).",
        "zh": "观测值（N*_Obs），依据官方来源计算，未作调整。区间为暂定（F4检验）。",
    },
    "dados_abertos_nota": {
        "pt": "Estes dados são abertos: ficam no repositório público do projeto no GitHub (data/diretorio/publicavel/), e o login protege as páginas do app, não os arquivos. Só entra o que foi levantado e testado, com fonte e identificador.",
        "en": "These data are open: they sit in the project's public GitHub repository (data/diretorio/publicavel/), and the login protects the app pages, not the files. Only what was gathered and tested is included, with source and identifier.",
        "es": "Estos datos son abiertos: están en el repositorio público del proyecto en GitHub (data/diretorio/publicavel/), y el login protege las páginas de la app, no los archivos. Solo entra lo recopilado y probado, con fuente e identificador.",
        "ja": "これらのデータは公開されています。プロジェクトのGitHub公開リポジトリ（data/diretorio/publicavel/）にあり、ログインが保護するのはアプリのページであってファイルではありません。収集して検証したものだけを、出典と識別子付きで収録しています。",
        "ko": "이 데이터는 공개되어 있습니다. 프로젝트의 GitHub 공개 저장소(data/diretorio/publicavel/)에 있으며, 로그인은 앱 페이지를 보호할 뿐 파일을 보호하지 않습니다. 수집하고 검증한 것만 출처와 식별자를 붙여 수록합니다.",
        "it": "Questi dati sono aperti: si trovano nel repository pubblico del progetto su GitHub (data/diretorio/publicavel/), e il login protegge le pagine dell'app, non i file. Entra solo ciò che è stato raccolto e verificato, con fonte e identificatore.",
        "fi": "Nämä tiedot ovat avoimia: ne ovat hankkeen julkisessa GitHub-repositoriossa (data/diretorio/publicavel/), ja kirjautuminen suojaa sovelluksen sivuja, ei tiedostoja. Mukana on vain kerätty ja testattu aineisto lähteineen ja tunnisteineen.",
        "fr": "Ces données sont ouvertes : elles se trouvent dans le dépôt GitHub public du projet (data/diretorio/publicavel/), et la connexion protège les pages de l'application, pas les fichiers. Seul ce qui a été recueilli et testé y figure, avec source et identifiant.",
        "zh": "这些数据是公开的：存放在项目的GitHub公开仓库（data/diretorio/publicavel/）中，登录保护的是应用页面而不是文件。仅收录已收集并经过检验的内容，并附来源和标识符。",
    },
    "n_obs_nota": {
        "pt": "N\\* é o valor observado (N\\*_Obs). Pelo teste F4 do PQDF-N\\*, as zonas são **provisórias**: a ordenação dos países é estável (Spearman ≥ 0,99), mas a zona de vários países muda com pequenas escolhas metodológicas (docs/testes_pqdf_n_estrela.md).",
        "en": "N\\* is the observed value (N\\*_Obs). Under test F4 of the PQDF-N\\*, the zones are **provisional**: the ranking of countries is stable (Spearman ≥ 0.99), but the zone of several countries changes with small methodological choices (docs/testes_pqdf_n_estrela.md).",
        "es": "N\\* es el valor observado (N\\*_Obs). Según la prueba F4 del PQDF-N\\*, las zonas son **provisionales**: el orden de los países es estable (Spearman ≥ 0,99), pero la zona de varios países cambia con pequeñas decisiones metodológicas (docs/testes_pqdf_n_estrela.md).",
        "ja": "N\\*は観測値（N\\*_Obs）です。PQDF-N\\*のテストF4により、ゾーンは**暫定**です。国の順位は安定していますが（Spearman ≥ 0.99）、小さな方法論上の選択で複数の国のゾーンが変わります（docs/testes_pqdf_n_estrela.md）。",
        "ko": "N\\*은 관측값(N\\*_Obs)입니다. PQDF-N\\*의 F4 검정에 따라 구간은 **잠정적**입니다. 국가 순위는 안정적이지만(Spearman ≥ 0.99), 작은 방법론적 선택에도 여러 국가의 구간이 바뀝니다(docs/testes_pqdf_n_estrela.md).",
        "it": "N\\* è il valore osservato (N\\*_Obs). Secondo il test F4 del PQDF-N\\*, le zone sono **provvisorie**: l'ordine dei paesi è stabile (Spearman ≥ 0,99), ma la zona di diversi paesi cambia con piccole scelte metodologiche (docs/testes_pqdf_n_estrela.md).",
        "fi": "N\\* on havaittu arvo (N\\*_Obs). PQDF-N\\*:n F4-testin mukaan vyöhykkeet ovat **alustavia**: maiden järjestys on vakaa (Spearman ≥ 0,99), mutta usean maan vyöhyke muuttuu pienillä menetelmällisillä valinnoilla (docs/testes_pqdf_n_estrela.md).",
        "fr": "Le N\\* est la valeur observée (N\\*_Obs). Selon le test F4 du PQDF-N\\*, les zones sont **provisoires** : le classement des pays est stable (Spearman ≥ 0,99), mais la zone de plusieurs pays change avec de petits choix méthodologiques (docs/testes_pqdf_n_estrela.md).",
        "zh": "N\\*为观测值（N\\*_Obs）。依据PQDF-N\\*的F4检验，各区间为**暂定**：国家排序稳定（Spearman ≥ 0.99），但若干国家的区间会随细微的方法选择而改变（docs/testes_pqdf_n_estrela.md）。",
    },
    "scatter_header": {
        "pt": "NGII_Obs vs Fator_Geracional (33 países, 2024)",
        "en": "NGII_Obs vs Fator_Geracional (33 countries, 2024)",
        "es": "NGII_Obs vs Fator_Geracional (33 países, 2024)",
        "ja": "NGII_Obs 対 Fator_Geracional（33か国、2024年）",
        "ko": "NGII_Obs 대 Fator_Geracional (33개국, 2024)",
        "it": "NGII_Obs vs Fator_Geracional (33 paesi, 2024)",
        "fi": "NGII_Obs vs Fator_Geracional (33 maata, 2024)",
        "fr": "NGII_Obs vs Fator_Geracional (33 pays, 2024)",
        "zh": "NGII_Obs 与 Fator_Geracional 对比（33个国家，2024年）",
    },
    "scatter_caption_leitura": {
        "pt": "Eixo X (NGII_Obs, escala log): potência geracional observada, sem ajustes — sem teto natural, por isso comprimido em escala logarítmica pra não esconder os países entre 0 e 4. Eixo Y (Fator_Geracional): TFR de hoje ÷ TFR de uma geração atrás — acima de 1 é fecundidade melhorando entre gerações, abaixo de 1 é piorando. Cor = perfil estrutural; tamanho da bolha = população. Atenção: N_Base = NGII_Obs × Fator_Geracional (multiplicação, não soma) — não é \"quanto mais pra cima-direita, melhor\": dois países podem ter o mesmo N\\* final em posições bem diferentes no gráfico.",
        "en": "X axis (NGII_Obs, log scale): observed generational power, with no adjustments — no natural ceiling, so compressed on a log scale to avoid hiding the countries between 0 and 4. Y axis (Fator_Geracional): today's TFR ÷ TFR one generation ago — above 1 means fertility improving across generations, below 1 means worsening. Color = structural profile; bubble size = population. Note: N_Base = NGII_Obs × Fator_Geracional (a product, not a sum) — it's not \"the further up-right, the better\": two countries can share the same final N\\* while sitting in very different spots on the chart.",
        "es": "Eje X (NGII_Obs, escala log): potencia generacional observada, sin ajustes — sin techo natural, por eso comprimido en escala logarítmica para no ocultar los países entre 0 y 4. Eje Y (Fator_Geracional): TFR de hoy ÷ TFR de una generación atrás — por encima de 1 la fecundidad mejora entre generaciones, por debajo de 1 empeora. Color = perfil estructural; tamaño de la burbuja = población. Atención: N_Base = NGII_Obs × Fator_Geracional (multiplicación, no suma) — no es «cuanto más arriba a la derecha, mejor»: dos países pueden tener el mismo N\\* final en posiciones muy distintas del gráfico.",
        "ja": "X軸（NGII_Obs、対数目盛）：調整を行わない観測された世代的パワー — 自然な上限がないため、0〜4の国々が隠れないよう対数目盛で圧縮しています。Y軸（Fator_Geracional）：現在のTFR ÷ 1世代前のTFR — 1を超えれば世代間で出生力が改善、1未満なら悪化を意味します。色＝構造プロファイル、バブルの大きさ＝人口。注意：N_Base = NGII_Obs × Fator_Geracional（和ではなく積）— 「右上ほど良い」わけではなく、同じN\\*でもグラフ上では大きく異なる位置になり得ます。",
        "ko": "X축(NGII_Obs, 로그 눈금): 조정하지 않은 관측된 세대적 역량 — 자연스러운 상한이 없어 0~4 사이 국가들이 가려지지 않도록 로그 눈금으로 압축했습니다. Y축(Fator_Geracional): 현재 TFR ÷ 한 세대 전 TFR — 1 초과는 세대 간 출산력 개선, 1 미만은 악화를 뜻합니다. 색 = 구조 프로필, 원 크기 = 인구. 주의: N_Base = NGII_Obs × Fator_Geracional(합이 아닌 곱) — \"오른쪽 위일수록 좋다\"가 아니며, 같은 N\\*라도 그래프에서 전혀 다른 위치에 있을 수 있습니다.",
        "it": "Asse X (NGII_Obs, scala log): potenza generazionale osservata, senza aggiustamenti — senza tetto naturale, perciò compresso in scala logaritmica per non nascondere i paesi tra 0 e 4. Asse Y (Fator_Geracional): TFR di oggi ÷ TFR di una generazione fa — sopra 1 la fecondità migliora tra le generazioni, sotto 1 peggiora. Colore = profilo strutturale; dimensione della bolla = popolazione. Attenzione: N_Base = NGII_Obs × Fator_Geracional (prodotto, non somma) — non vale «più in alto a destra, meglio»: due paesi possono avere lo stesso N\\* finale in posizioni molto diverse del grafico.",
        "fi": "X-akseli (NGII_Obs, logaritminen asteikko): havaittu sukupolvien välinen voima ilman oikaisuja — ei luonnollista kattoa, siksi puristettu logaritmisesti, jotta 0–4 välillä olevat maat eivät peity. Y-akseli (Fator_Geracional): nykyinen TFR ÷ TFR yksi sukupolvi sitten — yli 1 tarkoittaa hedelmällisyyden paranemista sukupolvien välillä, alle 1 heikkenemistä. Väri = rakenneprofiili; kuplan koko = väestö. Huomio: N_Base = NGII_Obs × Fator_Geracional (tulo, ei summa) — ei päde \"mitä ylemmäs oikealle, sen parempi\": kahdella maalla voi olla sama lopullinen N\\* kuvaajan hyvin eri kohdissa.",
        "fr": "Axe X (NGII_Obs, échelle log) : puissance générationnelle observée, sans ajustements — sans plafond naturel, donc compressée en échelle logarithmique pour ne pas masquer les pays entre 0 et 4. Axe Y (Fator_Geracional) : TFR d'aujourd'hui ÷ TFR d'il y a une génération — au-dessus de 1, la fécondité s'améliore entre générations ; en dessous de 1, elle se dégrade. Couleur = profil structurel ; taille de la bulle = population. Attention : N_Base = NGII_Obs × Fator_Geracional (produit, non somme) — ce n'est pas « plus en haut à droite, mieux » : deux pays peuvent avoir le même N\\* final à des positions très différentes du graphique.",
        "zh": "X轴（NGII_Obs，对数刻度）：未作调整的观测世代力量——没有自然上限，因此采用对数刻度压缩，以免0到4之间的国家被遮挡。Y轴（Fator_Geracional）：当前TFR ÷ 一代人之前的TFR——高于1表示代际间生育率改善，低于1表示恶化。颜色＝结构性画像；气泡大小＝人口。注意：N_Base = NGII_Obs × Fator_Geracional（乘积而非和）——并非“越靠右上越好”：两个国家可能N\\*相同，却位于图上截然不同的位置。",
    },
    "scatter_eixo_x_label": {
        "pt": "NGII_Obs (escala log)",
        "en": "NGII_Obs (log scale)",
        "es": "NGII_Obs (escala log)",
        "ja": "NGII_Obs（対数目盛）",
        "ko": "NGII_Obs (로그 눈금)",
        "it": "NGII_Obs (scala log)",
        "fi": "NGII_Obs (logaritminen asteikko)",
        "fr": "NGII_Obs (échelle log)",
        "zh": "NGII_Obs（对数刻度）",
    },
    "scatter_fallback": {
        "pt": "Gráfico indisponível: faltam dados ou a coluna `populacao` em `data/processed/n_index_2024.csv`.",
        "en": "Chart unavailable: missing data or the `populacao` column in `data/processed/n_index_2024.csv`.",
        "es": "Gráfico no disponible: faltan datos o la columna `populacao` en `data/processed/n_index_2024.csv`.",
        "ja": "グラフは利用できません：`data/processed/n_index_2024.csv` にデータまたは `populacao` 列がありません。",
        "ko": "차트를 사용할 수 없습니다: `data/processed/n_index_2024.csv`에 데이터 또는 `populacao` 열이 없습니다.",
        "it": "Grafico non disponibile: mancano dati o la colonna `populacao` in `data/processed/n_index_2024.csv`.",
        "fi": "Kaavio ei ole saatavilla: dataa tai `populacao`-sarake puuttuu tiedostosta `data/processed/n_index_2024.csv`.",
        "fr": "Graphique indisponible : données manquantes ou colonne `populacao` absente dans `data/processed/n_index_2024.csv`.",
        "zh": "图表不可用：`data/processed/n_index_2024.csv`中缺少数据或`populacao`列。",
    },
    "serie_historica_header": {
        "pt": "Evolução do N\\* — Série Histórica", "en": "N\\* Evolution — Historical Series",
        "es": "Evolución del N\\* — Serie Histórica", "ja": "N\\*の推移 — 過去のシリーズ",
        "ko": "N\\* 변화 추이 — 과거 시계열", "it": "Evoluzione dell'N\\* — Serie Storica",
        "fi": "N\\*:n kehitys — Historiallinen sarja", "fr": "Évolution du N\\* — Série historique",
        "zh": "N\\*演变 — 历史序列",
    },
    "selecione_paises_label": {
        "pt": "Selecione de 3 a 5 países", "en": "Select 3 to 5 countries",
        "es": "Seleccione de 3 a 5 países", "ja": "3〜5か国を選択してください",
        "ko": "3~5개국을 선택하세요", "it": "Seleziona da 3 a 5 paesi",
        "fi": "Valitse 3–5 maata", "fr": "Sélectionnez de 3 à 5 pays", "zh": "请选择3至5个国家",
    },
    "selecione_ao_menos_um_pais": {
        "pt": "Selecione ao menos um país para exibir a série histórica.",
        "en": "Select at least one country to display the historical series.",
        "es": "Seleccione al menos un país para mostrar la serie histórica.",
        "ja": "過去のシリーズを表示するには、少なくとも1か国を選択してください。",
        "ko": "과거 시계열을 표시하려면 최소 한 국가를 선택하세요.",
        "it": "Seleziona almeno un paese per visualizzare la serie storica.",
        "fi": "Valitse vähintään yksi maa nähdäksesi historiallisen sarjan.",
        "fr": "Sélectionnez au moins un pays pour afficher la série historique.",
        "zh": "请至少选择一个国家以显示历史序列。",
    },
    "serie_historica_indisponivel": {
        "pt": "Série histórica indisponível: `data/processed/n_index_historico.csv` ainda não foi gerado pelo pipeline (Fase 2+).",
        "en": "Historical series unavailable: `data/processed/n_index_historico.csv` hasn't been generated by the pipeline yet (Phase 2+).",
        "es": "Serie histórica no disponible: `data/processed/n_index_historico.csv` aún no ha sido generado por el pipeline (Fase 2+).",
        "ja": "過去のシリーズは利用できません：`data/processed/n_index_historico.csv` はまだパイプライン（フェーズ2+）で生成されていません。",
        "ko": "과거 시계열을 사용할 수 없습니다: `data/processed/n_index_historico.csv`가 아직 파이프라인(2단계+)에서 생성되지 않았습니다.",
        "it": "Serie storica non disponibile: `data/processed/n_index_historico.csv` non è ancora stato generato dalla pipeline (Fase 2+).",
        "fi": "Historiallinen sarja ei ole saatavilla: `data/processed/n_index_historico.csv` ei ole vielä putken (vaihe 2+) luoma.",
        "fr": "Série historique indisponible : `data/processed/n_index_historico.csv` n'a pas encore été généré par le pipeline (Phase 2+).",
        "zh": "历史序列不可用：流水线（第2阶段以上）尚未生成`data/processed/n_index_historico.csv`。",
    },
    "tabela_geracional_caption_ainu": {
        "pt": "Grade comparativa dos 33 países segundo o N\\* (Seção 9-A.7 da tese independente). Eixo horizontal = zona do Índice Narayama (Saturação/PEEC → Colapso/PEC); eixo vertical, dentro de cada zona = população atual, maior no topo. Mostra sempre os 33 países, independente dos filtros de Perfil/Região acima.",
        "en": "Comparative grid of the 33 countries by N\\* (independent-thesis Section 9-A.7). Horizontal axis = Narayama Index zone (Population Excess/PEEC → Collapse/PEC); vertical axis, within each zone = current population, largest at the top. Always shows all 33 countries, regardless of the Profile/Region filters above.",
        "es": "Cuadrícula comparativa de los 33 países según el N\\* (Sección 9-A.7 de la tesis independiente). Eje horizontal = zona del Índice Narayama (Saturación/PEEC → Colapso/PEC); eje vertical, dentro de cada zona = población actual, mayor arriba. Muestra siempre los 33 países, independientemente de los filtros de Perfil/Región de arriba.",
        "ja": "N\\*による33か国の比較グリッド（独立論文セクション9-A.7）。横軸＝ナラヤマ指数のゾーン（人口過剰/PEEC → 崩壊/PEC）、各ゾーン内の縦軸＝現在の人口（上ほど多い）。上部のプロファイル/地域フィルターにかかわらず、常に33か国すべてを表示します。",
        "ko": "N\\*에 따른 33개국 비교 그리드(독립 논문 9-A.7절). 가로축 = 나라야마 지수 구역(과잉 인구/PEEC → 붕괴/PEC); 각 구역 내 세로축 = 현재 인구(위로 갈수록 많음). 위의 프로필/지역 필터와 무관하게 항상 33개국 전체를 표시합니다.",
        "it": "Griglia comparativa dei 33 paesi secondo l'N\\* (Sezione 9-A.7 della tesi indipendente). Asse orizzontale = zona dell'Indice Narayama (Saturazione/PEEC → Collasso/PEC); asse verticale, all'interno di ogni zona = popolazione attuale, maggiore in alto. Mostra sempre i 33 paesi, indipendentemente dai filtri di Profilo/Regione sopra.",
        "fi": "33 maan vertailuruudukko N\\*:n mukaan (tutkimuksen osa 9-A.7). Vaaka-akseli = Narayama-indeksin vyöhyke (väestöylijäämä/PEEC → romahdus/PEC); pystyakseli kussakin vyöhykkeessä = nykyinen väestö, suurin ylhäällä. Näyttää aina kaikki 33 maata riippumatta yllä olevista profiili-/aluesuodattimista.",
        "fr": "Grille comparative des 33 pays selon le N\\* (Section 9-A.7 de la thèse indépendante). Axe horizontal = zone de l'indice de Narayama (Excès démographique/PEEC → Effondrement/PEC) ; axe vertical, au sein de chaque zone = population actuelle, la plus grande en haut. Affiche toujours les 33 pays, indépendamment des filtres Profil/Région ci-dessus.",
        "zh": "按N\\*划分的33个国家比较网格（独立论文第9-A.7节）。横轴=楢山指数区域（人口过剩/PEEC → 崩溃/PEC）；纵轴（各区域内）=当前人口，越靠上人口越多。无论上方的类型/地区筛选如何，始终显示全部33个国家。",
    },
    "farol_gap_caption": {
        "pt": "⚠️ **Lacuna registrada nos cards**: `farol (s/d)` aparece para 8 dos 33 países, sem perfil NTA coletado ainda. Os outros 25 já mostram o Fator_Alocativo real, calculado dos perfis NTA por idade (ver docs/definitions.md, seção 5).",
        "en": "⚠️ **Gap noted on the cards**: `farol (n/a)` shows for 8 of the 33 countries, with no NTA profile collected yet. The other 25 already show the real Fator_Alocativo, computed from the NTA age profiles (see docs/definitions.md, section 5).",
        "es": "⚠️ **Laguna registrada en las tarjetas**: `farol (s/d)` aparece para 8 de los 33 países, sin perfil NTA recopilado todavía. Los otros 25 ya muestran el Fator_Alocativo real, calculado a partir de los perfiles NTA por edad (ver docs/definitions.md, sección 5).",
        "ja": "⚠️ **カードに記録されたギャップ**：`farol (N/A)` は、まだNTAプロファイルが収集されていない33か国中8か国に表示されます。残りの25か国はすでに、年齢別NTAプロファイルから算出した実際のFator_Alocativoを表示しています（docs/definitions.md、セクション5参照）。",
        "ko": "⚠️ **카드에 표시된 공백**: `farol (N/A)`는 아직 NTA 프로파일이 수집되지 않은 33개국 중 8개국에 표시됩니다. 나머지 25개국은 연령별 NTA 프로파일로 계산한 실제 Fator_Alocativo를 이미 표시합니다(docs/definitions.md 5절 참고).",
        "it": "⚠️ **Lacuna registrata nelle card**: `farol (n/d)` appare per 8 dei 33 paesi, senza ancora un profilo NTA raccolto. Gli altri 25 mostrano già il Fator_Alocativo reale, calcolato dai profili NTA per età (vedi docs/definitions.md, sezione 5).",
        "fi": "⚠️ **Kortteihin merkitty aukko**: `farol (N/A)` näkyy 8:lle 33 maasta, joilta NTA-profiilia ei ole vielä kerätty. Muut 25 näyttävät jo todellisen Fator_Alocativon, joka on laskettu ikäryhmittäisistä NTA-profiileista (katso docs/definitions.md, osa 5).",
        "fr": "⚠️ **Lacune signalée sur les cartes** : `farol (n/d)` apparaît pour 8 des 33 pays, sans profil NTA encore collecté. Les 25 autres affichent déjà le Fator_Alocativo réel, calculé à partir des profils NTA par âge (voir docs/definitions.md, section 5).",
        "zh": "⚠️ **卡片中标注的空缺**：`farol (N/A)` 显示在33个国家中尚未收集NTA概况的8个国家上。其余25个国家已经显示根据分年龄NTA概况计算出的真实Fator_Alocativo（见docs/definitions.md第5节）。",
    },
    "caption_arrow_ainu": {
        "pt": "**A seta compara dois cenários no mesmo ano (2074), não hoje vs. futuro**: P_tendência → P_eq. **P_tendência**: população em 2074 se a fecundidade real de cada país seguir sem mudança (dado real UN WPP 2024, variante \"Zero migration\"). **P_eq**: população em 2074 num cenário PROPOSTO em que o país converge linearmente até TFR=2,1 ao longo de 25 anos (2024-2049) e mantém essa taxa por mais 25 anos (2049-2074) — formalização do autor (2026-07-16), P_eq = P_E(t_c + 25), t_c = 2049, sempre com migração zerada. Comparar as duas no mesmo ano isola o efeito da recuperação de fecundidade da simples inércia etária (que sozinha já pode fazer a população crescer por décadas, mesmo sem mudança nenhuma — caso do Brasil). **Não é uma previsão nem um dado direto da ONU**: os nascimentos usados na simulação de P_eq são reais, só escalados pela razão entre a TFR proposta e a TFR real projetada pela ONU, ano a ano — óbitos ficam com o valor real. Simplificação documentada, não um modelo de coorte por idade — ver docs/definitions.md, seção 8.",
        "en": "**The arrow compares two scenarios in the same year (2074), not today vs. the future**: P_tendência → P_eq. **P_tendência**: population in 2074 if each country's real fertility continues unchanged (real UN WPP 2024 data, \"Zero migration\" variant). **P_eq**: population in 2074 under a PROPOSED scenario where the country converges linearly to TFR=2.1 over 25 years (2024-2049) and holds that rate for 25 more years (2049-2074) — the author's formalization (2026-07-16), P_eq = P_E(t_c + 25), t_c = 2049, always with zero migration. Comparing both in the same year isolates the effect of fertility recovery from plain age inertia (which alone can already make a population grow for decades, even with no change at all — Brazil's case). **This is not a forecast nor direct UN data**: the births used in the P_eq simulation are real, only scaled by the ratio between the proposed TFR and the UN's real projected TFR, year by year — deaths keep their real value. A documented simplification, not an age-cohort model — see docs/definitions.md, section 8.",
        "es": "**La flecha compara dos escenarios en el mismo año (2074), no hoy vs. futuro**: P_tendencia → P_eq. **P_tendencia**: población en 2074 si la fecundidad real de cada país continúa sin cambios (dato real UN WPP 2024, variante \"Zero migration\"). **P_eq**: población en 2074 bajo un escenario PROPUESTO en que el país converge linealmente hasta TFR=2,1 a lo largo de 25 años (2024-2049) y mantiene esa tasa por 25 años más (2049-2074) — formalización del autor (2026-07-16), P_eq = P_E(t_c + 25), t_c = 2049, siempre con migración cero. Comparar ambas en el mismo año aísla el efecto de la recuperación de fecundidad de la simple inercia etaria (que por sí sola ya puede hacer crecer la población por décadas, aun sin cambio alguno — caso de Brasil). **No es una previsión ni un dato directo de la ONU**: los nacimientos usados en la simulación de P_eq son reales, solo escalados por la razón entre la TFR propuesta y la TFR real proyectada por la ONU, año a año — las defunciones mantienen el valor real. Simplificación documentada, no un modelo de cohorte por edad — ver docs/definitions.md, sección 8.",
        "ja": "**この矢印は同じ年（2074年）の2つのシナリオを比較するもので、今日対未来ではありません**：P_tendência → P_eq。**P_tendência**：各国の実際の出生力が変わらず続いた場合の2074年の人口（実際のUN WPP 2024データ、「Zero migration」バリアント）。**P_eq**：その国が25年間（2024-2049年）でTFR=2.1に線形収束し、その後さらに25年間（2049-2074年）そのTFRを維持するという、提案されたシナリオでの2074年の人口 — 著者による定式化（2026年7月16日）、P_eq = P_E(t_c + 25)、t_c = 2049、常に移民ゼロ。同じ年で両者を比較することで、出生力回復の効果を単なる年齢構成の慣性（それだけでも何十年も人口を増加させうる — ブラジルの例）から切り離せます。**これは予測でも国連の直接データでもありません**：P_eqのシミュレーションに使われる出生数は実データで、提案TFRと国連の実際の予測TFRとの比率で年ごとに調整されているだけです — 死亡数は実際の値のままです。文書化された簡略化であり、年齢コーホートモデルではありません — docs/definitions.md、セクション8参照。",
        "ko": "**화살표는 오늘 대 미래가 아니라 같은 해(2074년)의 두 시나리오를 비교합니다**: P_tendência → P_eq. **P_tendência**: 각국의 실제 출산력이 변화 없이 지속될 경우 2074년의 인구(UN WPP 2024 실제 데이터, \"Zero migration\" 변형). **P_eq**: 해당 국가가 25년(2024-2049)에 걸쳐 TFR=2.1로 선형 수렴하고 이후 25년(2049-2074) 더 그 비율을 유지한다는 제안된 시나리오에서의 2074년 인구 — 저자의 공식화(2026-07-16), P_eq = P_E(t_c + 25), t_c = 2049, 항상 이주는 0으로 가정. 같은 해에 두 값을 비교하면 출산력 회복의 효과를 단순한 연령 관성(이것만으로도 아무 변화 없이 수십 년간 인구가 증가할 수 있음 — 브라질 사례)에서 분리할 수 있습니다. **이것은 예측도 유엔의 직접 데이터도 아닙니다**: P_eq 시뮬레이션에 사용된 출생아 수는 실제이며, 제안된 TFR과 유엔이 실제로 예측한 TFR의 비율로 매년 조정될 뿐입니다 — 사망자 수는 실제 값을 유지합니다. 문서화된 단순화이며 연령 코호트 모델이 아닙니다 — docs/definitions.md 8절 참고.",
        "it": "**La freccia confronta due scenari nello stesso anno (2074), non oggi vs. futuro**: P_tendencia → P_eq. **P_tendencia**: popolazione nel 2074 se la fecondità reale di ogni paese continuasse invariata (dato reale UN WPP 2024, variante \"Zero migration\"). **P_eq**: popolazione nel 2074 in uno scenario PROPOSTO in cui il paese converge linearmente a TFR=2,1 nell'arco di 25 anni (2024-2049) e mantiene quel tasso per altri 25 anni (2049-2074) — formalizzazione dell'autore (2026-07-16), P_eq = P_E(t_c + 25), t_c = 2049, sempre con migrazione zero. Confrontare i due nello stesso anno isola l'effetto del recupero della fecondità dalla semplice inerzia anagrafica (che da sola può già far crescere la popolazione per decenni, anche senza alcun cambiamento — caso del Brasile). **Non è una previsione né un dato diretto dell'ONU**: le nascite usate nella simulazione di P_eq sono reali, solo scalate dal rapporto tra la TFR proposta e la TFR reale proiettata dall'ONU, anno per anno — i decessi mantengono il valore reale. Semplificazione documentata, non un modello di coorte per età — vedi docs/definitions.md, sezione 8.",
        "fi": "**Nuoli vertaa kahta skenaariota samana vuonna (2074), ei tätä päivää tulevaisuuteen**: P_tendencia → P_eq. **P_tendencia**: väestö vuonna 2074, jos kunkin maan todellinen hedelmällisyys jatkuu muuttumattomana (todellinen UN WPP 2024 -data, \"Zero migration\" -variantti). **P_eq**: väestö vuonna 2074 EHDOTETUSSA skenaariossa, jossa maa lähestyy lineaarisesti TFR=2,1:tä 25 vuoden aikana (2024-2049) ja pitää sen tason vielä 25 vuotta (2049-2074) — tekijän formalisointi (2026-07-16), P_eq = P_E(t_c + 25), t_c = 2049, aina nollamuutolla. Kummankin vertaaminen samana vuonna erottaa hedelmällisyyden elpymisen vaikutuksen pelkästä ikärakenteen hitaudesta (joka yksinään voi jo kasvattaa väestöä vuosikymmeniä ilman mitään muutosta — Brasilian tapaus). **Tämä ei ole ennuste eikä suora YK-data**: P_eq-simulaatiossa käytetyt syntyvyysluvut ovat todellisia, vain skaalattu ehdotetun ja YK:n todella ennustaman TFR:n suhteella vuosittain — kuolleisuus säilyy todellisena. Dokumentoitu yksinkertaistus, ei ikäkohorttimalli — katso docs/definitions.md, osa 8.",
        "fr": "**La flèche compare deux scénarios la même année (2074), pas aujourd'hui contre le futur** : P_tendencia → P_eq. **P_tendencia** : population en 2074 si la fécondité réelle de chaque pays se poursuit sans changement (donnée réelle UN WPP 2024, variante \"Zero migration\"). **P_eq** : population en 2074 dans un scénario PROPOSÉ où le pays converge linéairement vers un TFR=2,1 sur 25 ans (2024-2049) puis maintient ce taux 25 années de plus (2049-2074) — formalisation de l'auteur (2026-07-16), P_eq = P_E(t_c + 25), t_c = 2049, toujours avec migration nulle. Comparer les deux la même année isole l'effet du redressement de la fécondité de la simple inertie d'âge (qui à elle seule peut déjà faire croître la population pendant des décennies, même sans aucun changement — cas du Brésil). **Ce n'est ni une prévision ni une donnée directe de l'ONU** : les naissances utilisées dans la simulation de P_eq sont réelles, seulement mises à l'échelle par le rapport entre le TFR proposé et le TFR réel projeté par l'ONU, année par année — les décès conservent leur valeur réelle. Simplification documentée, pas un modèle de cohorte par âge — voir docs/definitions.md, section 8.",
        "zh": "**箭头比较的是同一年（2074年）的两种情景，而非今天与未来的对比**：P_tendência → P_eq。**P_tendência**：如果各国实际生育率保持不变，2074年的人口（联合国UN WPP 2024真实数据，\"Zero migration\"情景）。**P_eq**：在一个提议情景下2074年的人口——该国在25年内（2024-2049年）线性收敛至TFR=2.1，并在此后25年（2049-2074年）保持该水平——作者的公式化表述（2026年7月16日），P_eq = P_E(t_c + 25)，t_c = 2049，始终假设零迁移。在同一年比较两者，可以将生育率恢复的效果与单纯的年龄结构惯性（仅凭这一点就可能让人口在几十年内持续增长，即使毫无变化——巴西即是如此）区分开。**这不是预测，也不是联合国的直接数据**：P_eq模拟中使用的出生人数是真实的，只是按提议TFR与联合国实际预测TFR的比率逐年调整——死亡人数保持真实值。这是一种有文档记录的简化，而非按年龄分组的队列模型——见docs/definitions.md第8节。",
    },
    "dados_insuficientes_tabela_geracional": {
        "pt": "Dados insuficientes para montar a tabela geracional.", "en": "Insufficient data to build the generational table.",
        "es": "Datos insuficientes para montar la tabla generacional.", "ja": "世代表を作成するにはデータが不十分です。",
        "ko": "세대 표를 만들기에 데이터가 부족합니다.", "it": "Dati insufficienti per costruire la tabella generazionale.",
        "fi": "Riittämättömät tiedot sukupolvitaulukon luomiseksi.", "fr": "Données insuffisantes pour construire le tableau générationnel.",
        "zh": "数据不足，无法生成世代表。",
    },
    "glossario_header": {
        "pt": "Glossário", "en": "Glossary", "es": "Glosario", "ja": "用語集",
        "ko": "용어집", "it": "Glossario", "fi": "Sanasto", "fr": "Glossaire", "zh": "术语表",
    },
    "glossario_intro": {
        "pt": "Todos os termos e siglas da tese independente, em ordem de aparição — inclui conceitos de fases futuras ainda não implementadas neste projeto (Anexo 14 da tese independente V1_1).",
        "en": "All terms and acronyms from the independent thesis, in order of appearance — includes concepts from future phases not yet implemented in this project (independent thesis V1_1, Annex 14).",
        "es": "Todos los términos y siglas de la tesis independiente, en orden de aparición — incluye conceptos de fases futuras aún no implementadas en este proyecto (Anexo 14 de la tesis independiente V1_1).",
        "ja": "独立論文のすべての用語と略語を、登場順に記載 — 本プロジェクトではまだ実装されていない将来フェーズの概念も含む（独立論文V1_1、附属書14）。",
        "ko": "독립 논문의 모든 용어와 약어를 등장 순서대로 수록 — 이 프로젝트에서 아직 구현되지 않은 향후 단계의 개념도 포함(독립 논문 V1_1, 부록 14).",
        "it": "Tutti i termini e le sigle della tesi indipendente, in ordine di apparizione — include concetti di fasi future non ancora implementate in questo progetto (Allegato 14 della tesi indipendente V1_1).",
        "fi": "Kaikki tutkimuksen termit ja lyhenteet esiintymisjärjestyksessä — sisältää käsitteitä tulevista vaiheista, joita ei ole vielä toteutettu tässä projektissa (tutkimus V1_1, liite 14).",
        "fr": "Tous les termes et acronymes de la thèse indépendante, dans l'ordre d'apparition — inclut des concepts de phases futures pas encore implémentées dans ce projet (Annexe 14 de la thèse indépendante V1_1).",
        "zh": "独立论文中所有术语和缩写，按出现顺序排列——包括本项目尚未实现的未来阶段概念（独立论文V1_1附录14）。",
    },
    "footer_ainu": {
        "pt": "**Dados**: UN World Population Prospects  \n**Metodologia**: Tese Independente \"Do Dilema de Narayama ao Oikoceno Civilizacional\" V1_1  \n**Documentação**: [docs/definitions.md](../../docs/definitions.md)  \n**Versão pública**: [narayama.live](https://narayama.live)",
        "en": "**Data**: UN World Population Prospects  \n**Methodology**: Independent Thesis \"From Narayama's Dilemma to the Civilizational Oikocene\" V1_1  \n**Documentation**: [docs/definitions.md](../../docs/definitions.md)  \n**Public version**: [narayama.live](https://narayama.live)",
        "es": "**Datos**: UN World Population Prospects  \n**Metodología**: Tesis Independiente \"Del Dilema de Narayama al Oikoceno Civilizacional\" V1_1  \n**Documentación**: [docs/definitions.md](../../docs/definitions.md)  \n**Versión pública**: [narayama.live](https://narayama.live)",
        "ja": "**データ**: UN World Population Prospects  \n**方法論**: 独立研究『ナラヤマのジレンマから文明的オイコセーンへ』V1_1  \n**ドキュメント**: [docs/definitions.md](../../docs/definitions.md)  \n**公開版**: [narayama.live](https://narayama.live)",
        "ko": "**데이터**: UN World Population Prospects  \n**방법론**: 독립 논문 『나라야마의 딜레마에서 문명적 오이코세까지』 V1_1  \n**문서**: [docs/definitions.md](../../docs/definitions.md)  \n**공개 버전**: [narayama.live](https://narayama.live)",
        "it": "**Dati**: UN World Population Prospects  \n**Metodologia**: Tesi Indipendente \"Dal Dilemma di Narayama all'Oikocene Civilizzazionale\" V1_1  \n**Documentazione**: [docs/definitions.md](../../docs/definitions.md)  \n**Versione pubblica**: [narayama.live](https://narayama.live)",
        "fi": "**Data**: UN World Population Prospects  \n**Menetelmä**: Itsenäinen tutkimus \"Narayaman dilemmasta sivilisaation Oikoseeniin\" V1_1  \n**Dokumentaatio**: [docs/definitions.md](../../docs/definitions.md)  \n**Julkinen versio**: [narayama.live](https://narayama.live)",
        "fr": "**Données** : UN World Population Prospects  \n**Méthodologie** : Thèse Indépendante \"Du Dilemme de Narayama à l'Oïcocène Civilisationnel\" V1_1  \n**Documentation** : [docs/definitions.md](../../docs/definitions.md)  \n**Version publique** : [narayama.live](https://narayama.live)",
        "zh": "**数据**：UN World Population Prospects  \n**方法论**：独立论文《从楢山难题到文明世的宜居纪》V1_1  \n**文档**：[docs/definitions.md](../../docs/definitions.md)  \n**公开版本**：[narayama.live](https://narayama.live)",
    },
}

# -----------------------------------------------------------------------
# Glossário (Anexo 14 da tese V1_1) — termos e siglas de todo o projeto,
# não só do que já está implementado. `resumido=True` marca os termos
# que aparecem de fato na tela do narayama.live (versão pública, lista
# curta); ainu.systems mostra a lista completa. Nomes de acrônimo (N\\*,
# NGII, PEC etc.) ficam constantes; só os ~7 nomes conceituais em
# português (Farol Institucional, Flor de Narayama etc.) são
# traduzidos, usando a mesma tradução já adotada no resumo/abstract da
# própria tese onde existe (ex.: "Oikoceno Civilizacional" -> "Civilizational
# Oikocene", já usado no rodapé).
#
# As entradas de zonas usam os limiares das 5 zonas implementadas no
# pipeline e exibidas nos dois sites (0,71 / 0,90 / 1,40 / 2,00); ver
# docs/definitions.md, seção 7.
# -----------------------------------------------------------------------

GLOSSARIO: list[dict] = [
    {
        "termo": "AINU", "resumido": True,
        "pt": "Sistema computacional que calcula o N\\* e demais índices pra os 33 países da amostra. narayama.live é a interface pública (12 países); ainu.systems, a interface restrita a pesquisadores.",
        "en": "The computational system that calculates N\\* and the other indices for the 33 countries in the sample. narayama.live is the public interface (12 countries); ainu.systems, the interface restricted to researchers.",
        "es": "Sistema computacional que calcula el N\\* y los demás índices para los 33 países de la muestra. narayama.live es la interfaz pública (12 países); ainu.systems, la interfaz restringida a investigadores.",
        "ja": "サンプル33か国のN\\*および他の指標を計算する計算システム。narayama.liveは公開インターフェース（12か国）、ainu.systemsは研究者向けの限定インターフェースです。",
        "ko": "표본 33개국의 N\\* 및 기타 지수를 계산하는 전산 시스템. narayama.live는 공개 인터페이스(12개국)이고, ainu.systems는 연구자 전용 인터페이스입니다.",
        "it": "Sistema computazionale che calcola l'N\\* e gli altri indici per i 33 paesi del campione. narayama.live è l'interfaccia pubblica (12 paesi); ainu.systems, l'interfaccia riservata ai ricercatori.",
        "fi": "Laskentajärjestelmä, joka laskee N\\*:n ja muut indeksit otoksen 33 maalle. narayama.live on julkinen käyttöliittymä (12 maata); ainu.systems on tutkijoille rajattu käyttöliittymä.",
        "fr": "Système informatique qui calcule le N\\* et les autres indices pour les 33 pays de l'échantillon. narayama.live est l'interface publique (12 pays) ; ainu.systems, l'interface réservée aux chercheurs.",
        "zh": "为样本中33个国家计算N\\*及其他指数的计算系统。narayama.live是公开界面（12个国家）；ainu.systems是仅限研究人员使用的界面。",
    },
    {
        "termo": "N\\* / N_Base", "resumido": True,
        "pt": "O Índice de Narayama Sistêmico. N_Base = NGII_Obs × Fator_Geracional (núcleo puramente demográfico, observado); N\\* = N\\*_Obs = √N_Base (normalização por raiz quadrada). Mede a capacidade endógena de renovação geracional ao longo de ~25 anos.",
        "en": "The Systemic Narayama Index. N_Base = NGII_Obs × Fator_Geracional (purely demographic, observed core); N\\* = N\\*_Obs = √N_Base (square-root normalization). Measures the endogenous capacity for generational renewal over ~25 years.",
        "es": "El Índice de Narayama Sistémico. N_Base = NGII_Obs × Fator_Geracional (núcleo puramente demográfico, observado); N\\* = N\\*_Obs = √N_Base (normalización por raíz cuadrada). Mide la capacidad endógena de renovación generacional a lo largo de ~25 años.",
        "ja": "システミック・ナラヤマ指数。N_Base = NGII_Obs × Fator_Geracional（純粋に人口統計学的で観測に基づく核）；N\\* = N\\*_Obs = √N_Base（平方根による正規化）。約25年にわたる内生的な世代更新能力を測定します。",
        "ko": "체계적 나라야마 지수. N_Base = NGII_Obs × Fator_Geracional(순수 인구통계학적·관측 기반 핵심); N\\* = N\\*_Obs = √N_Base(제곱근 정규화). 약 25년에 걸친 내생적 세대 갱신 능력을 측정합니다.",
        "it": "L'Indice di Narayama Sistemico. N_Base = NGII_Obs × Fator_Geracional (nucleo puramente demografico, osservato); N\\* = N\\*_Obs = √N_Base (normalizzazione con radice quadrata). Misura la capacità endogena di rinnovamento generazionale su ~25 anni.",
        "fi": "Systeeminen Narayama-indeksi. N_Base = NGII_Obs × Fator_Geracional (puhtaasti demografinen, havaittu ydin); N\\* = N\\*_Obs = √N_Base (neliöjuurinormalisointi). Mittaa endogeenista sukupolvien uusiutumiskykyä noin 25 vuoden aikana.",
        "fr": "L'indice de Narayama systémique. N_Base = NGII_Obs × Fator_Geracional (noyau purement démographique, observé) ; N\\* = N\\*_Obs = √N_Base (normalisation par racine carrée). Mesure la capacité endogène de renouvellement générationnel sur ~25 ans.",
        "zh": "系统性楢山指数。N_Base = NGII_Obs × Fator_Geracional（纯人口统计学、基于观测的核心）；N\\* = N\\*_Obs = √N_Base（平方根归一化）。衡量约25年间的内生世代更新能力。",
    },
    {
        "termo": "NGII", "resumido": False,
        "pt": "Índice de Potência Geracional, componente primário do N_Base. NGII_Obs = (Pop_Base/Pop_Topo) × (Nascimentos/Mortes), calculado direto das fontes oficiais, sem ajustes; os ajustes do PQDF-N\\* entram só como cenários separados.",
        "en": "Generational Power Index, the primary component of N_Base. NGII_Obs = (Pop_Base/Pop_Topo) × (Births/Deaths), computed directly from official sources, with no adjustments; the PQDF-N\\* adjustments enter only as separate scenarios.",
        "es": "Índice de Potencia Generacional, componente primario del N_Base. NGII_Obs = (Pop_Base/Pop_Topo) × (Nacimientos/Muertes), calculado directamente de las fuentes oficiales, sin ajustes; los ajustes del PQDF-N\\* entran solo como escenarios separados.",
        "ja": "世代力指数、N_Baseの主要成分。NGII_Obs = (Pop_Base/Pop_Topo) × (出生数/死亡数)、公的資料から直接算出し調整は行いません。PQDF-N\\*の調整は別個のシナリオとしてのみ扱います。",
        "ko": "세대 역량 지수, N_Base의 주요 구성요소. NGII_Obs = (Pop_Base/Pop_Topo) × (출생수/사망수), 공식 자료에서 직접 산출하며 조정하지 않습니다. PQDF-N\\*의 조정은 별도 시나리오로만 반영됩니다.",
        "it": "Indice di Potenza Generazionale, componente primaria dell'N_Base. NGII_Obs = (Pop_Base/Pop_Topo) × (Nascite/Morti), calcolato direttamente dalle fonti ufficiali, senza aggiustamenti; gli aggiustamenti del PQDF-N\\* entrano solo come scenari separati.",
        "fi": "Sukupolvien voimaindeksi, N_Basen ensisijainen komponentti. NGII_Obs = (Pop_Base/Pop_Topo) × (Syntyvyys/Kuolleisuus), laskettu suoraan virallisista lähteistä ilman oikaisuja; PQDF-N\\*:n oikaisut esiintyvät vain erillisinä skenaarioina.",
        "fr": "Indice de puissance générationnelle, composante principale du N_Base. NGII_Obs = (Pop_Base/Pop_Topo) × (Naissances/Décès), calculé directement à partir des sources officielles, sans ajustements ; les ajustements du PQDF-N\\* n'interviennent que comme scénarios séparés.",
        "zh": "世代力量指数，N_Base的主要组成部分。NGII_Obs = (Pop_Base/Pop_Topo) × (出生数/死亡数)，直接依据官方来源计算，不作调整；PQDF-N\\*的调整仅作为单独的情景出现。",
    },
    {
        "termo": "Fator_Geracional", "resumido": False,
        "pt": "Componente do N_Base que captura a trajetória intergeracional da fecundidade: TFR de hoje ÷ TFR de uma geração atrás (~25 anos). Acima de 1 é fecundidade melhorando; abaixo de 1, piorando.",
        "en": "The N_Base component that captures the intergenerational fertility trajectory: today's TFR ÷ TFR one generation ago (~25 years). Above 1 means improving fertility; below 1, worsening.",
        "es": "Componente del N_Base que captura la trayectoria intergeneracional de la fecundidad: TFR de hoy ÷ TFR de una generación atrás (~25 años). Por encima de 1 es fecundidad mejorando; por debajo de 1, empeorando.",
        "ja": "世代間の出生力の推移を捉えるN_Baseの成分：今日のTFR÷1世代前（約25年前）のTFR。1より上は出生力改善、1より下は悪化を意味する。",
        "ko": "세대 간 출산력 추이를 포착하는 N_Base의 구성요소: 오늘의 TFR ÷ 한 세대(약 25년) 전 TFR. 1보다 크면 출산력 개선, 1보다 작으면 악화를 의미.",
        "it": "Componente dell'N_Base che cattura la traiettoria intergenerazionale della fecondità: TFR odierno ÷ TFR di una generazione fa (~25 anni). Sopra 1 significa fecondità in miglioramento; sotto 1, in peggioramento.",
        "fi": "N_Basen komponentti, joka kuvaa hedelmällisyyden sukupolvien välistä kehitystä: tämän päivän TFR ÷ yhden sukupolven (~25 vuotta) takainen TFR. Yli 1 tarkoittaa paranevaa hedelmällisyyttä; alle 1, heikkenevää.",
        "fr": "Composante du N_Base qui capture la trajectoire intergénérationnelle de la fécondité : TFR d'aujourd'hui ÷ TFR d'une génération plus tôt (~25 ans). Au-dessus de 1, la fécondité s'améliore ; en dessous de 1, elle se dégrade.",
        "zh": "捕捉世代间生育率轨迹的N_Base组成部分：今天的TFR÷一代人（约25年）前的TFR。大于1表示生育率改善；小于1表示恶化。",
    },
    {
        "termo": None, "nome_zona": "Colapso de Narayama (PEC)", "resumido": True,
        "pt": "Zona crítica do N\\*: N\\* < 0,71. Colapso de difícil reversão.",
        "en": "Critical zone of N\\*: N\\* < 0.71. Collapse that is hard to reverse.",
        "es": "Zona crítica del N\\*: N\\* < 0,71. Colapso de difícil reversión.",
        "ja": "N\\*の危機ゾーン：N\\* < 0.71。元に戻すことが難しい崩壊。",
        "ko": "N\\*의 위험 구역: N\\* < 0.71. 되돌리기 어려운 붕괴.",
        "it": "Zona critica dell'N\\*: N\\* < 0,71. Collasso di difficile reversibilità.",
        "fi": "N\\*:n kriittinen vyöhyke: N\\* < 0,71. Vaikeasti käännettävä romahdus.",
        "fr": "Zone critique du N\\* : N\\* < 0,71. Effondrement difficile à inverser.",
        "zh": "N\\*的临界区：N\\* < 0.71。难以逆转的崩溃。",
    },
    {
        "termo": None, "nome_zona": "Tensão Acelerada", "resumido": True,
        "pt": "Zona de alerta precoce por baixo: 0,71 ≤ N\\* < 0,90.",
        "en": "Early-warning zone from below: 0.71 ≤ N\\* < 0.90.",
        "es": "Zona de alerta temprana por abajo: 0,71 ≤ N\\* < 0,90.",
        "ja": "下方向の早期警戒ゾーン：0.71 ≤ N\\* < 0.90。",
        "ko": "하방 조기 경보 구역: 0.71 ≤ N\\* < 0.90.",
        "it": "Zona di allerta precoce dal basso: 0,71 ≤ N\\* < 0,90.",
        "fi": "Varhaisvaroituksen vyöhyke alhaalta: 0,71 ≤ N\\* < 0,90.",
        "fr": "Zone d'alerte précoce par le bas : 0,71 ≤ N\\* < 0,90.",
        "zh": "下行早期预警区：0.71 ≤ N\\* < 0.90。",
    },
    {
        "termo": None, "nome_zona": "Ponto de Equilíbrio Autossustentável (PEA)", "resumido": True,
        "pt": "Zona ideal: 0,90 ≤ N\\* < 1,40 — a faixa central da escala, nem colapso nem saturação.",
        "en": "The ideal zone: 0.90 ≤ N\\* < 1.40 — the central band of the scale, neither collapse nor saturation.",
        "es": "Zona ideal: 0,90 ≤ N\\* < 1,40 — la franja central de la escala, ni colapso ni saturación.",
        "ja": "理想ゾーン：0.90 ≤ N\\* < 1.40 — 尺度の中央帯、崩壊でも飽和でもない。",
        "ko": "이상적 구역: 0.90 ≤ N\\* < 1.40 — 척도의 중앙 구간, 붕괴도 포화도 아님.",
        "it": "Zona ideale: 0,90 ≤ N\\* < 1,40 — la fascia centrale della scala, né collasso né saturazione.",
        "fi": "Ihannevyöhyke: 0,90 ≤ N\\* < 1,40 — asteikon keskikaista, ei romahdus eikä kyllästymä.",
        "fr": "Zone idéale : 0,90 ≤ N\\* < 1,40 — la bande centrale de l'échelle, ni effondrement ni saturation.",
        "zh": "理想区域：0.90 ≤ N\\* < 1.40——量表的中间地带，既非崩溃也非饱和。",
    },
    {
        "termo": None, "nome_zona": "Tensão Populacional", "resumido": True,
        "pt": "Zona de alerta precoce por excesso: 1,40 ≤ N\\* < 2,00.",
        "en": "Early-warning zone from excess: 1.40 ≤ N\\* < 2.00.",
        "es": "Zona de alerta temprana por exceso: 1,40 ≤ N\\* < 2,00.",
        "ja": "過剰側の早期警戒ゾーン：1.40 ≤ N\\* < 2.00。",
        "ko": "과잉 측 조기 경보 구역: 1.40 ≤ N\\* < 2.00.",
        "it": "Zona di allerta precoce per eccesso: 1,40 ≤ N\\* < 2,00.",
        "fi": "Varhaisvaroituksen vyöhyke ylijäämän puolelta: 1,40 ≤ N\\* < 2,00.",
        "fr": "Zone d'alerte précoce par excès : 1,40 ≤ N\\* < 2,00.",
        "zh": "过剩一侧的早期预警区：1.40 ≤ N\\* < 2.00。",
    },
    {
        "termo": None, "nome_zona": "Saturação por Excesso de Contingente (PEEC)", "resumido": True,
        "pt": "Zona crítica por excesso: N\\* ≥ 2,00. Crescimento populacional acelerado além da capacidade de absorção institucional.",
        "en": "Critical excess zone: N\\* ≥ 2.00. Population growth accelerating beyond institutional absorption capacity.",
        "es": "Zona crítica por exceso: N\\* ≥ 2,00. Crecimiento poblacional acelerado más allá de la capacidad de absorción institucional.",
        "ja": "過剰による危機ゾーン：N\\* ≥ 2.00。人口増加が制度的な受容能力を超えて加速している状態。",
        "ko": "초과로 인한 위기 구역: N\\* ≥ 2.00. 인구 증가가 제도적 수용 능력을 넘어 가속화됨.",
        "it": "Zona critica per eccesso: N\\* ≥ 2,00. Crescita demografica accelerata oltre la capacità di assorbimento istituzionale.",
        "fi": "Kriittinen ylivyöhyke: N\\* ≥ 2,00. Väestönkasvu kiihtyy yli institutionaalisen vastaanottokyvyn.",
        "fr": "Zone critique par excès : N\\* ≥ 2,00. Croissance démographique accélérée au-delà de la capacité d'absorption institutionnelle.",
        "zh": "因过剩而产生的危机区域：N\\* ≥ 2.00。人口增长速度超过了制度吸纳能力。",
    },
    {
        "termo": "Fator_Alocativo", "resumido": False,
        "pt": "Condicionante direto do N\\* (não multiplicador do N_Base): C(0-25)/C(65+) (C = consumo total por idade do NTA). Mede a prioridade institucional entre coortes. É a medida do NTAI e produz o Farol Institucional.",
        "en": "A direct qualifier of N\\* (not a multiplier of N_Base): C(0-25)/C(65+) (C = total consumption by age, from the NTA). Measures institutional priority between cohorts. It is the measure of the NTAI and produces the Institutional Beacon.",
        "es": "Condicionante directo del N\\* (no multiplicador del N_Base): C(0-25)/C(65+) (C = consumo total por edad del NTA). Mide la prioridad institucional entre cohortes. Es la medida del NTAI y produce el Faro Institucional.",
        "ja": "N\\*の直接的な条件因子（N_Baseの乗数ではない）：C(0-25)/C(65+) (C = NTAの年齢別総消費)。コーホート間の制度的優先順位を測定。NTAIの測定値であり、Farol Institucional（制度的ファロール）を導く。",
        "ko": "N\\*의 직접적 조건 요소(N_Base의 승수가 아님): C(0-25)/C(65+) (C = NTA의 연령별 총소비). 코호트 간 제도적 우선순위를 측정. NTAI의 측정값이며 Farol Institucional(제도적 등대)을 산출함.",
        "it": "Condizionante diretto dell'N\\* (non moltiplicatore dell'N_Base): C(0-25)/C(65+) (C = consumo totale per età dell'NTA). Misura la priorità istituzionale tra coorti. È la misura dell'NTAI e produce il Faro Istituzionale.",
        "fi": "N\\*:n suora ehto (ei N_Basen kerroin): C(0-25)/C(65+) (C = NTA:n ikäkohtainen kokonaiskulutus). Mittaa institutionaalista priorisointia kohorttien välillä. Se on NTAI:n mittari ja tuottaa Institutionaalisen majakan (Farol Institucional).",
        "fr": "Un conditionneur direct du N\\* (pas un multiplicateur du N_Base) : C(0-25)/C(65+) (C = consommation totale par âge du NTA). Mesure la priorité institutionnelle entre cohortes. C'est la mesure du NTAI et elle produit le Phare Institutionnel.",
        "zh": "N\\*的直接调节因子（不是N_Base的乘数）：C(0-25)/C(65+) (C = NTA的分年龄总消费)。衡量各世代间的制度优先级。它是NTAI的度量，并产生制度灯塔（Farol Institucional）。",
    },
    {
        "termo": "Farol Institucional (+/n/−)", "resumido": True,
        "pt": "Indicador ao lado do N\\* que mostra se o presente institucional reforça (+) ou reverte (−) o destino demográfico. Deriva do Fator_Alocativo; não altera o N_Base.",
        "en": "The indicator next to N\\* showing whether the institutional present reinforces (+) or reverses (−) the demographic destiny. Derived from Fator_Alocativo; doesn't change N_Base.",
        "es": "Indicador junto al N\\* que muestra si el presente institucional refuerza (+) o revierte (−) el destino demográfico. Deriva del Fator_Alocativo; no altera el N_Base.",
        "ja": "制度的現在が人口統計学的な運命を強化（+）するか反転（−）するかを示すN\\*横の指標。Fator_Alocativoから導出され、N_Baseは変更しない。",
        "ko": "제도적 현재가 인구통계학적 운명을 강화(+)하는지 반전(−)시키는지를 보여주는 N\\* 옆의 지표. Fator_Alocativo에서 파생되며, N_Base는 변경하지 않음.",
        "it": "Indicatore accanto all'N\\* che mostra se il presente istituzionale rafforza (+) o inverte (−) il destino demografico. Deriva dal Fator_Alocativo; non altera l'N_Base.",
        "fi": "N\\*:n vieressä oleva ilmaisin, joka näyttää, vahvistaako (+) vai kääntääkö (−) institutionaalinen nykyhetki demografisen kohtalon. Johdettu Fator_Alocativosta; ei muuta N_Basea.",
        "fr": "L'indicateur à côté du N\\* montrant si le présent institutionnel renforce (+) ou inverse (−) le destin démographique. Dérivé du Fator_Alocativo ; ne modifie pas le N_Base.",
        "zh": "N\\*旁边的指标，显示制度现状是强化（+）还是逆转（−）人口命运。源自Fator_Alocativo；不改变N_Base。",
    },
    {
        "termo": "NTA (National Transfer Accounts)", "resumido": True,
        "pt": "Metodologia internacional (Lee & Mason) que mede fluxos econômicos entre faixas etárias. Base do Fator_Alocativo; integrada para 25 dos 33 países (os com perfil NTA coletado — ver docs/definitions.md, seção 5).",
        "en": "The international methodology (Lee & Mason) measuring economic flows between age groups. The basis of Fator_Alocativo; integrated for 25 of the 33 countries (those with a collected NTA profile — see docs/definitions.md, section 5).",
        "es": "Metodología internacional (Lee & Mason) que mide flujos económicos entre grupos de edad. Base del Fator_Alocativo; integrada para 25 de los 33 países (los que tienen perfil NTA recopilado — ver docs/definitions.md, sección 5).",
        "ko": "연령대 간 경제적 흐름을 측정하는 국제 방법론(Lee & Mason). Fator_Alocativo의 기반; 33개국 중 25개국(수집된 NTA 프로파일이 있는 국가)에 통합됨 — docs/definitions.md 5절 참고.",
        "ja": "年齢層間の経済フローを測定する国際的な方法論（Lee & Mason）。Fator_Alocativoの基盤；33か国中25か国（NTAプロファイルが収集済みの国）に統合済み — docs/definitions.md、セクション5参照。",
        "it": "Metodologia internazionale (Lee & Mason) che misura i flussi economici tra fasce d'età. Base del Fator_Alocativo; integrata per 25 dei 33 paesi (quelli con un profilo NTA raccolto — vedi docs/definitions.md, sezione 5).",
        "fi": "Kansainvälinen menetelmä (Lee & Mason), joka mittaa taloudellisia virtoja ikäryhmien välillä. Fator_Alocativon perusta; integroitu 25:lle 33 maasta (niille, joilta NTA-profiili on kerätty — katso docs/definitions.md, osa 5).",
        "fr": "La méthodologie internationale (Lee & Mason) mesurant les flux économiques entre tranches d'âge. Base du Fator_Alocativo ; intégrée pour 25 des 33 pays (ceux dotés d'un profil NTA collecté — voir docs/definitions.md, section 5).",
        "zh": "衡量各年龄组间经济流动的国际方法论（Lee & Mason）。是Fator_Alocativo的基础；已为33个国家中的25个（已收集NTA概况的国家）整合——见docs/definitions.md第5节。",
    },
    {
        "termo": "NTTA (National Time Transfer Accounts)", "resumido": False,
        "pt": "Extensão da NTA que inclui tempo não remunerado de cuidado (doméstico, educação parental, cuidado de idosos). Valida o conceito de CHR desta tese independente.",
        "en": "An NTA extension that includes unpaid care time (domestic, parental education, elder care). Validates this independent thesis's CHR concept.",
        "es": "Extensión de la NTA que incluye tiempo no remunerado de cuidado (doméstico, educación parental, cuidado de mayores). Valida el concepto de CHR de esta tesis independiente.",
        "ja": "無償のケア時間（家事、親の教育、高齢者ケア）を含むNTAの拡張。本独立論文のCHR概念を裏付ける。",
        "ko": "무급 돌봄 시간(가사, 부모 교육, 노인 돌봄)을 포함하는 NTA의 확장. 이 독립 논문의 CHR 개념을 뒷받침함.",
        "it": "Estensione della NTA che include il tempo di cura non retribuito (domestico, educazione parentale, cura degli anziani). Convalida il concetto di CHR di questa tesi indipendente.",
        "fi": "NTA:n laajennus, joka sisältää palkattoman hoiva-ajan (kotityö, vanhempainkasvatus, vanhustenhoito). Vahvistaa tämän tutkimuksen CHR-käsitteen.",
        "fr": "Une extension de la NTA incluant le temps de soin non rémunéré (domestique, éducation parentale, soin aux aînés). Valide le concept de CHR de cette thèse indépendante.",
        "zh": "NTA的扩展，纳入无偿照护时间（家务、亲职教育、老年照护）。验证了本独立论文的CHR概念。",
    },
    {
        "termo": "Perfis A–E", "resumido": False,
        "pt": "Classificação estrutural-demográfica dos 33 países, de alta fecundidade/estrutura jovem (A) a envelhecimento crítico (E). A maioria dos países é uma composição ponderada de 2-3 perfis adjacentes, não um perfil único.",
        "en": "The structural-demographic classification of the 33 countries, from high fertility/young structure (A) to critical aging (E). Most countries are a weighted composition of 2-3 adjacent profiles, not a single profile.",
        "es": "Clasificación estructural-demográfica de los 33 países, de alta fecundidad/estructura joven (A) a envejecimiento crítico (E). La mayoría de los países es una composición ponderada de 2-3 perfiles adyacentes, no un perfil único.",
        "ja": "高出生率/若年構造（A）から危機的高齢化（E）までの33か国の構造的・人口統計的分類。ほとんどの国は単一プロファイルではなく、隣接する2〜3のプロファイルの加重構成である。",
        "ko": "고출산율/젊은 구조(A)에서 위기적 고령화(E)까지의 33개국 구조적-인구통계학적 분류. 대부분의 국가는 단일 프로필이 아니라 인접한 2~3개 프로필의 가중 구성임.",
        "it": "Classificazione strutturale-demografica dei 33 paesi, da alta fecondità/struttura giovane (A) a invecchiamento critico (E). La maggior parte dei paesi è una composizione ponderata di 2-3 profili adiacenti, non un profilo unico.",
        "fi": "33 maan rakenteellis-demografinen luokittelu korkeasta hedelmällisyydestä/nuoresta rakenteesta (A) kriittiseen ikääntymiseen (E). Useimmat maat ovat 2-3 vierekkäisen profiilin painotettu yhdistelmä, ei yksittäinen profiili.",
        "fr": "La classification structurelle-démographique des 33 pays, de forte fécondité/structure jeune (A) au vieillissement critique (E). La plupart des pays sont une composition pondérée de 2-3 profils adjacents, pas un profil unique.",
        "zh": "33个国家的结构性人口分类，从高生育率/年轻结构（A）到严重老龄化（E）。大多数国家是2-3个相邻类型的加权组合，而非单一类型。",
    },
    {
        "termo": "DDI", "resumido": False,
        "pt": "Código de discagem internacional do país, usado como identificador visual nos cards da Tabela Geracional.",
        "en": "The country's international dialing code, used as a visual identifier on the Generational Table cards.",
        "es": "Código de discado internacional del país, usado como identificador visual en las tarjetas de la Tabla Generacional.",
        "ja": "国の国際電話番号、世代表のカードで視覚的な識別子として使用される。",
        "ko": "세대 표 카드에서 시각적 식별자로 사용되는 국가 국제 전화 코드.",
        "it": "Il prefisso di composizione internazionale del paese, usato come identificatore visivo nelle card della Tabella Generazionale.",
        "fi": "Maan kansainvälinen puhelinsuuntanumero, käytetään visuaalisena tunnisteena sukupolvitaulukon korteissa.",
        "fr": "L'indicatif téléphonique international du pays, utilisé comme identifiant visuel sur les cartes du Tableau générationnel.",
        "zh": "国际拨号代码，用作世代表卡片上的视觉标识符。",
    },
    {
        "termo": "P_2.1 / P_conv", "resumido": True,
        "pt": "População ao final da rampa de recuperação proposta de 25 anos (t_c = 2049), quando a TFR proposta atinge 2,1. Ver também P_eq e P_tendência.",
        "en": "The population at the end of the proposed 25-year recovery ramp (t_c = 2049), when the proposed TFR reaches 2.1. See also P_eq and P_tendência.",
        "es": "Población al final de la rampa de recuperación propuesta de 25 años (t_c = 2049), cuando la TFR propuesta alcanza 2,1. Ver también P_eq y P_tendencia.",
        "ja": "提案された25年間の回復ランプの終わり（t_c = 2049年）における人口、提案TFRが2.1に達した時点。P_eqおよびP_tendênciaも参照。",
        "ko": "제안된 25년 회복 램프가 끝나는 시점(t_c = 2049)의 인구, 제안된 TFR이 2.1에 도달했을 때. P_eq와 P_tendência도 참고.",
        "it": "La popolazione alla fine della rampa di recupero proposta di 25 anni (t_c = 2049), quando la TFR proposta raggiunge 2,1. Vedi anche P_eq e P_tendencia.",
        "fi": "Väestö ehdotetun 25 vuoden elpymisrampin lopussa (t_c = 2049), kun ehdotettu TFR saavuttaa 2,1. Katso myös P_eq ja P_tendencia.",
        "fr": "La population à la fin de la rampe de redressement proposée de 25 ans (t_c = 2049), lorsque le TFR proposé atteint 2,1. Voir aussi P_eq et P_tendencia.",
        "zh": "在提议的25年恢复渐进期结束时（t_c = 2049年）的人口，此时提议的TFR达到2.1。另见P_eq和P_tendência。",
    },
    {
        "termo": "P_eq", "resumido": True,
        "pt": "População 25 anos depois de P_2.1 (2074), mantendo TFR = 2,1 o período todo. Cenário PROPOSTO, não dado direto da ONU — ver docs/definitions.md, seção 8.",
        "en": "The population 25 years after P_2.1 (2074), holding TFR = 2.1 throughout. A PROPOSED scenario, not direct UN data — see docs/definitions.md, section 8.",
        "es": "Población 25 años después de P_2.1 (2074), manteniendo TFR = 2,1 todo el período. Escenario PROPUESTO, no dato directo de la ONU — ver docs/definitions.md, sección 8.",
        "ja": "P_2.1の25年後（2074年）の人口、その間TFR = 2.1を維持。提案されたシナリオであり、国連の直接データではない — docs/definitions.md、セクション8参照。",
        "ko": "P_2.1의 25년 후(2074년) 인구, 그 기간 내내 TFR = 2.1을 유지. 제안된 시나리오이며 유엔의 직접 데이터가 아님 — docs/definitions.md 8절 참고.",
        "it": "La popolazione 25 anni dopo P_2.1 (2074), mantenendo TFR = 2,1 per tutto il periodo. Scenario PROPOSTO, non un dato diretto dell'ONU — vedi docs/definitions.md, sezione 8.",
        "fi": "Väestö 25 vuotta P_2.1:n jälkeen (2074), pitäen TFR = 2,1 koko ajan. EHDOTETTU skenaario, ei suora YK-data — katso docs/definitions.md, osa 8.",
        "fr": "La population 25 ans après P_2.1 (2074), maintenant un TFR = 2,1 tout du long. Un scénario PROPOSÉ, pas une donnée directe de l'ONU — voir docs/definitions.md, section 8.",
        "zh": "P_2.1之后25年（2074年）的人口，期间始终保持TFR = 2.1。这是一个提议情景，而非联合国的直接数据——见docs/definitions.md第8节。",
    },
    {
        "termo": "P_tendência", "resumido": True,
        "pt": "População em 2074 seguindo a trajetória real de fecundidade da ONU, sem nenhuma mudança de política. Comparado a P_eq no mesmo ano, pra isolar o efeito da recuperação de fecundidade da simples inércia etária.",
        "en": "The population in 2074 following the UN's real fertility trajectory, with no policy change at all. Compared to P_eq in the same year, to isolate the effect of fertility recovery from plain age inertia.",
        "es": "Población en 2074 siguiendo la trayectoria real de fecundidad de la ONU, sin ningún cambio de política. Comparada con P_eq en el mismo año, para aislar el efecto de la recuperación de fecundidad de la simple inercia etaria.",
        "ja": "政策変更が一切ない、国連の実際の出生力トラジェクトリーに従った2074年の人口。出生力回復の効果を単なる年齢構成の慣性から切り離すため、同じ年のP_eqと比較される。",
        "ko": "정책 변화가 전혀 없는 경우 유엔의 실제 출산력 궤적을 따른 2074년의 인구. 출산력 회복 효과를 단순한 연령 관성과 분리하기 위해 같은 해의 P_eq와 비교됨.",
        "it": "La popolazione nel 2074 seguendo la traiettoria reale di fecondità dell'ONU, senza alcun cambiamento di politica. Confrontata con P_eq nello stesso anno, per isolare l'effetto del recupero della fecondità dalla semplice inerzia anagrafica.",
        "fi": "Väestö vuonna 2074 seuraten YK:n todellista hedelmällisyyskehitystä, ilman mitään politiikkamuutosta. Verrataan P_eq:hun samana vuonna, jotta hedelmällisyyden elpymisen vaikutus voidaan erottaa pelkästä ikärakenteen hitaudesta.",
        "fr": "La population en 2074 suivant la trajectoire réelle de fécondité de l'ONU, sans aucun changement de politique. Comparée à P_eq la même année, pour isoler l'effet du redressement de la fécondité de la simple inertie d'âge.",
        "zh": "在没有任何政策变化的情况下，遵循联合国真实生育率轨迹的2074年人口。与同一年的P_eq进行比较，以将生育率恢复的效果与单纯的年龄结构惯性区分开。",
    },
    {
        "termo": "Provedor Geracional", "resumido": False,
        "pt": "Coorte de 25-65 anos: força de trabalho atual e única formadora da força de trabalho futura, via URSS.",
        "en": "The 25-65 age cohort: today's workforce and the only one forming the future workforce, via the URSS/SRUS.",
        "es": "Cohorte de 25-65 años: fuerza de trabajo actual y única formadora de la fuerza de trabajo futura, vía la URSS.",
        "ja": "25〜65歳のコーホート：現在の労働力であり、URSSを通じて将来の労働力を形成する唯一の存在。",
        "ko": "25-65세 코호트: 현재의 노동력이자 SRUS를 통해 미래 노동력을 형성하는 유일한 주체.",
        "it": "La coorte 25-65 anni: forza lavoro attuale e unica a formare la forza lavoro futura, tramite la USRS.",
        "fi": "25-65-vuotiaiden kohortti: nykyinen työvoima ja ainoa, joka muodostaa tulevan työvoiman SRUS:n kautta.",
        "fr": "La cohorte des 25-65 ans : la main-d'œuvre actuelle et la seule à former la main-d'œuvre future, via l'USRD.",
        "zh": "25-65岁世代：当前的劳动力，也是通过SRUS形成未来劳动力的唯一群体。",
    },
    {
        "termo": "URSS (Unidade de Reprodução Social Sustentável)", "resumido": False,
        "pt": "Estrutura familiar/civil responsável pela formação do CHR e continuidade geracional. Ativo civilizacional primário, não beneficiária de política social. Tipologia: **padrão** (o casal que participa do ciclo reprodutivo e forma seus descendentes; há continuidade quando a geração formada ingressa no ciclo reprodutivo); **adaptada** (desde a origem não reproduz integralmente o padrão biológico; acolhe, cuida, forma e transmite; somente o ingresso dos descendentes formados no ciclo padrão retoma a continuidade, e sem ele é fonte não renovável); **recombinada** (originalmente padrão, sofre ruptura e rearranja-se; recompõe cuidado, renda, formação e vínculos, mas a recomposição não restaura a reprodução). Adaptar e recombinar recompõe funções; não substitui a renovação que deixou de ocorrer.",
        "en": "The family/civil structure responsible for CHR formation and generational continuity. A primary civilizational asset, not a welfare beneficiary. Typology: **standard** (the couple that takes part in the reproductive cycle and forms its descendants; continuity exists when the generation formed enters the reproductive cycle); **adapted** (from the outset it does not fully reproduce the biological pattern; it receives, cares for, forms and transmits; only the entry of the descendants it formed into the standard cycle resumes continuity, and without it the unit is a non-renewable source); **recombined** (originally standard, it suffers a rupture and rearranges itself; it recomposes care, income, formation and bonds, but recomposition does not restore reproduction). Adapting and recombining recompose functions; they do not replace the renewal that ceased to occur.",
        "es": "Estructura familiar/civil responsable de la formación del CHR y la continuidad generacional. Activo civilizacional primario, no beneficiaria de política social. Tipología: **estándar** (la pareja que participa en el ciclo reproductivo y forma a sus descendientes; hay continuidad cuando la generación formada ingresa en el ciclo reproductivo); **adaptada** (desde su origen no reproduce íntegramente el patrón biológico; acoge, cuida, forma y transmite; solo el ingreso de los descendientes formados en el ciclo estándar retoma la continuidad, y sin él es una fuente no renovable); **recombinada** (originalmente estándar, sufre una ruptura y se reorganiza; recompone cuidado, renta, formación y vínculos, pero la recomposición no restaura la reproducción). Adaptar y recombinar recompone funciones; no sustituye la renovación que dejó de ocurrir.",
        "ja": "CHRの形成と世代の継続に責任を持つ家族・市民構造。福祉の受益者ではなく、文明の一次的資産。類型:**標準型**(生殖の周期に参加し、子孫を形成する夫婦。形成された世代が生殖の周期に入るとき、連続性が成り立ちます)、**適応型**(当初から生物学的な標準を完全には再現せず、受け入れ、ケアし、形成し、伝えます。形成した子孫が標準の周期に入ることだけが連続性を再開させ、それがなければ再生不可能な源泉です)、**再結合型**(もとは標準型で、断絶を経て組み直されたもの。ケア・所得・形成・絆を再構成しますが、再構成は再生産を回復しません)。適応と再結合は機能を組み直すものであり、起こらなくなった更新の代わりにはなりません。",
        "ko": "CHR 형성과 세대 연속성을 책임지는 가족/시민 구조. 복지 수혜자가 아니라 문명의 1차 자산. 유형: **표준형**(생식 주기에 참여하고 자손을 양육·형성하는 부부. 형성된 세대가 생식 주기에 진입할 때 연속성이 성립합니다), **적응형**(처음부터 생물학적 표준을 온전히 재현하지 않으며, 받아들이고 돌보고 형성하고 전수합니다. 형성한 자손이 표준 주기에 진입해야만 연속성이 재개되며, 그렇지 않으면 재생 불가능한 원천입니다), **재결합형**(본래 표준이었으나 단절을 겪고 다시 구성된 단위. 돌봄·소득·형성·유대를 재구성하지만, 재구성은 재생산을 회복하지 않습니다). 적응과 재결합은 기능을 재구성할 뿐, 일어나지 않게 된 갱신을 대신하지 못합니다.",
        "it": "Struttura familiare/civile responsabile della formazione del CHR e della continuità generazionale. Attivo civilizzazionale primario, non beneficiaria di politiche sociali. Tipologia: **standard** (la coppia che partecipa al ciclo riproduttivo e forma i propri discendenti; vi è continuità quando la generazione formata entra nel ciclo riproduttivo); **adattata** (fin dall'origine non riproduce integralmente il modello biologico; accoglie, cura, forma e trasmette; solo l'ingresso dei discendenti formati nel ciclo standard riprende la continuità, e senza di esso è una fonte non rinnovabile); **ricombinata** (originariamente standard, subisce una rottura e si riorganizza; ricompone cura, reddito, formazione e legami, ma la ricomposizione non ripristina la riproduzione). Adattare e ricombinare ricompone funzioni; non sostituisce il rinnovamento che ha smesso di avvenire.",
        "fi": "Perhe-/kansalaisrakenne, joka vastaa CHR:n muodostumisesta ja sukupolvien jatkuvuudesta. Ensisijainen sivilisaation voimavara, ei sosiaalietuuksien saaja. Tyypit: **vakiomuotoinen** (lisääntymiskiertoon osallistuva pari, joka kasvattaa jälkeläisensä; jatkuvuus toteutuu, kun kasvatettu sukupolvi siirtyy lisääntymiskiertoon); **mukautettu** (ei alusta alkaen toista biologista perusmallia kokonaan; se ottaa vastaan, hoivaa, kasvattaa ja välittää; vain sen kasvattamien jälkeläisten siirtyminen vakiokiertoon palauttaa jatkuvuuden, ja ilman sitä se on uusiutumaton lähde); **uudelleen yhdistynyt** (alun perin vakiomuotoinen, kokee katkoksen ja järjestyy uudelleen; se kokoaa uudelleen hoivan, tulot, kasvatuksen ja siteet, mutta uudelleenjärjestely ei palauta lisääntymistä). Mukauttaminen ja yhdistäminen kokoavat uudelleen tehtäviä; ne eivät korvaa uusiutumista, jota ei enää tapahdu.",
        "fr": "La structure familiale/civile responsable de la formation du CHR et de la continuité générationnelle. Un actif civilisationnel primaire, pas une bénéficiaire de politique sociale. Typologie : **standard** (le couple qui participe au cycle reproductif et forme ses descendants ; il y a continuité lorsque la génération formée entre dans le cycle reproductif) ; **adaptée** (dès l'origine, elle ne reproduit pas intégralement le modèle biologique ; elle accueille, soigne, forme et transmet ; seule l'entrée des descendants formés dans le cycle standard rétablit la continuité, faute de quoi elle est une source non renouvelable) ; **recomposée** (à l'origine standard, elle subit une rupture et se réorganise ; elle recompose le soin, le revenu, la formation et les liens, mais la recomposition ne restaure pas la reproduction). Adapter et recomposer recompose des fonctions ; cela ne remplace pas le renouvellement qui a cessé de se produire.",
        "zh": "负责CHR形成和世代延续的家庭/民间结构。是文明的首要资产，而非社会福利受益者。类型:**标准型**(参与生育周期并养育、培养后代的夫妇;当培养出的一代进入生育周期时,延续性成立);**适应型**(从一开始就未完整再现生物学标准;它接纳、照护、培养和传承;只有其培养的后代进入标准周期,延续性才得以恢复,否则它是不可再生的来源);**重组型**(原为标准型,经历断裂后重新组合;它重建照护、收入、培养和纽带,但重组并不恢复生育)。适应与重组只是重建功能,不能替代已不再发生的更新。",
    },
    {
        "termo": "CHR (Capital Humano Relacional)", "resumido": False,
        "pt": "A formação profissionalizante e socializante que pais exercem sobre os filhos. Insubstituível, inelástica, sem remuneração — ao contrário do CHF.",
        "en": "The professionalizing and socializing formation parents provide their children. Irreplaceable, inelastic, unpaid — unlike CHF.",
        "es": "La formación profesionalizante y socializadora que los padres ejercen sobre los hijos. Insustituible, inelástica, sin remuneración — a diferencia del CHF.",
        "ja": "親が子供に対して行う専門化・社会化の形成。代替不可能で非弾力的、無報酬 — CHFとは異なる。",
        "ko": "부모가 자녀에게 행하는 전문화 및 사회화 형성. 대체 불가능하고 비탄력적이며 무보수 — CHF와는 다름.",
        "it": "La formazione professionalizzante e socializzante che i genitori esercitano sui figli. Insostituibile, anelastica, non retribuita — a differenza del CHF.",
        "fi": "Ammatillistava ja sosiaalistava kasvatus, jota vanhemmat antavat lapsilleen. Korvaamaton, joustamaton, palkaton — toisin kuin CHF.",
        "fr": "La formation professionnalisante et socialisante que les parents exercent sur leurs enfants. Irremplaçable, inélastique, non rémunérée — contrairement au CHF.",
        "zh": "父母对子女进行的职业化和社会化培养。不可替代、无弹性、无报酬——与CHF不同。",
    },
    {
        "termo": "CHF (Capital Humano Formal)", "resumido": False,
        "pt": "Capital humano produzido por instituições de ensino formal. Delegável e substituível por tecnologia — ao contrário do CHR.",
        "en": "Human capital produced by formal education institutions. Delegable and replaceable by technology — unlike CHR.",
        "es": "Capital humano producido por instituciones de enseñanza formal. Delegable y sustituible por tecnología — a diferencia del CHR.",
        "ja": "正規の教育機関によって生産される人的資本。委任可能で技術による代替が可能 — CHRとは異なる。",
        "ko": "공식 교육기관이 생산하는 인적 자본. 위임 가능하고 기술로 대체 가능함 — CHR과는 다름.",
        "it": "Capitale umano prodotto da istituzioni di istruzione formale. Delegabile e sostituibile dalla tecnologia — a differenza del CHR.",
        "fi": "Muodollisten koulutuslaitosten tuottama inhimillinen pääoma. Delegoitavissa ja teknologialla korvattavissa — toisin kuin CHR.",
        "fr": "Le capital humain produit par les institutions d'enseignement formel. Délégable et remplaçable par la technologie — contrairement au CHR.",
        "zh": "由正规教育机构产生的人力资本。可委托，且可被技术替代——与CHR不同。",
    },
    {
        "termo": "Flor de Narayama", "resumido": False,
        "pt": "Framework de 5 pilares (NGII, NCII, NTAI, NSII, NGIO), também chamado Pentagonia de Narayama, pra diagnóstico multidimensional da sustentabilidade intergeracional, com o N\\* no centro.",
        "en": "A 5-pillar framework (NGII, NCII, NTAI, NSII, NGIO), also called the Narayama Pentagonia, for multidimensional diagnosis of intergenerational sustainability, with N\\* at the center.",
        "es": "Marco de 5 pilares (NGII, NCII, NTAI, NSII, NGIO), también llamado Pentagonia de Narayama, para el diagnóstico multidimensional de la sostenibilidad intergeneracional, con el N\\* en el centro.",
        "ja": "世代間持続可能性の多次元診断のための5本柱フレームワーク（NGII、NCII、NTAI、NSII、NGIO）。ナラヤマのペンタゴニア（Pentagonia de Narayama）とも呼ばれ、中心にN\\*がある。",
        "ko": "세대 간 지속가능성의 다차원 진단을 위한 5개 기둥 프레임워크(NGII, NCII, NTAI, NSII, NGIO). 나라야마의 펜타고니아(Pentagonia de Narayama)라고도 하며, 중심에 N\\*가 있음.",
        "it": "Framework a 5 pilastri (NGII, NCII, NTAI, NSII, NGIO), detto anche Pentagonia di Narayama, per la diagnosi multidimensionale della sostenibilità intergenerazionale, con l'N\\* al centro.",
        "fi": "Viiden pilarin kehys (NGII, NCII, NTAI, NSII, NGIO), jota kutsutaan myös Narayaman Pentagoniaksi, sukupolvien välisen kestävyyden moniulotteiseen diagnosointiin; N\\* on keskellä.",
        "fr": "Un cadre à 5 piliers (NGII, NCII, NTAI, NSII, NGIO), aussi appelé Pentagonia de Narayama, pour le diagnostic multidimensionnel de la durabilité intergénérationnelle, avec le N\\* au centre.",
        "zh": "由5个支柱（NGII、NCII、NTAI、NSII、NGIO）组成的框架，也称楢山五角花（Pentagonia de Narayama），用于对代际可持续性进行多维诊断，N\\*位于中心。",
    },
    {
        "termo": "NCII (Índice de Coesão Civilizacional Intergeracional)", "resumido": False,
        "pt": "Pilar 2 da Pentagonia de Narayama. Mede confiança institucional e transmissão de identidade entre gerações. No AINU, é a média entre a confiança interpessoal e a confiança institucional (WVS, EVS e Latinobarómetro).",
        "en": "Pillar 2 of the Narayama Pentagonia. Measures institutional trust and identity transmission across generations. In AINU, it is the average of interpersonal trust and institutional trust (WVS, EVS and Latinobarómetro).",
        "es": "Pilar 2 de la Pentagonia de Narayama. Mide la confianza institucional y la transmisión de identidad entre generaciones. En el AINU, es el promedio entre la confianza interpersonal y la confianza institucional (WVS, EVS y Latinobarómetro).",
        "ja": "ナラヤマ・ペンタゴニアの柱2。世代間の制度的信頼とアイデンティティの継承を測定。AINUでは、対人信頼と制度信頼の平均（WVS、EVS、Latinobarómetro）。",
        "ko": "나라야마 펜타고니아의 기둥 2. 세대 간 제도적 신뢰와 정체성 전달을 측정. AINU에서는 대인 신뢰와 제도 신뢰의 평균(WVS, EVS, Latinobarómetro).",
        "it": "Pilastro 2 della Pentagonia di Narayama. Misura la fiducia istituzionale e la trasmissione dell'identità tra generazioni. Nell'AINU è la media tra fiducia interpersonale e fiducia istituzionale (WVS, EVS e Latinobarómetro).",
        "fi": "Narayaman Pentagonian pilari 2. Mittaa institutionaalista luottamusta ja identiteetin siirtymistä sukupolvien välillä. AINU:ssa se on ihmisten välisen ja institutionaalisen luottamuksen keskiarvo (WVS, EVS ja Latinobarómetro).",
        "fr": "Pilier 2 de la Pentagonia de Narayama. Mesure la confiance institutionnelle et la transmission d'identité entre générations. Dans l'AINU, c'est la moyenne entre la confiance interpersonnelle et la confiance institutionnelle (WVS, EVS et Latinobarómetro).",
        "zh": "楢山五角花的支柱2。衡量世代间的制度信任与身份传承。在AINU中，为人际信任与制度信任的平均值（WVS、EVS和Latinobarómetro）。",
    },
    {
        "termo": "NTAI (Índice de Transferência Intergeracional)", "resumido": False,
        "pt": "Pilar 3 da Pentagonia de Narayama. Mede a capacidade institucional de transferências intergeracionais sustentáveis, sem endividamento público de longo prazo. É operacionalizado pelo Fator_Alocativo e reportado pelo Farol Institucional.",
        "en": "Pillar 3 of the Narayama Pentagonia. Measures institutional capacity for sustainable intergenerational transfers, without long-term public debt. It is operationalized by the Fator_Alocativo and reported through the Institutional Beacon.",
        "es": "Pilar 3 de la Pentagonia de Narayama. Mide la capacidad institucional de transferencias intergeneracionales sostenibles, sin endeudamiento público de largo plazo. Se operacionaliza con el Fator_Alocativo y se reporta mediante el Faro Institucional.",
        "ja": "ナラヤマ・ペンタゴニアの柱3。長期的な公的債務なしに持続可能な世代間移転を行う制度的能力を測定。Fator_Alocativoで運用化され、Farol Institucional（制度的ファロール）で報告される。",
        "ko": "나라야마 펜타고니아의 기둥 3. 장기적인 공공 부채 없이 지속가능한 세대 간 이전을 수행하는 제도적 역량을 측정. Fator_Alocativo로 구현되며 Farol Institucional(제도적 등대)로 보고됨.",
        "it": "Pilastro 3 della Pentagonia di Narayama. Misura la capacità istituzionale di trasferimenti intergenerazionali sostenibili, senza indebitamento pubblico a lungo termine. È operazionalizzato dal Fator_Alocativo e riportato tramite il Faro Istituzionale.",
        "fi": "Narayaman Pentagonian pilari 3. Mittaa institutionaalista kykyä kestäviin sukupolvien välisiin siirtoihin ilman pitkäaikaista julkista velkaa. Se operationalisoidaan Fator_Alocativolla ja raportoidaan Institutionaalisen majakan (Farol Institucional) kautta.",
        "fr": "Pilier 3 de la Pentagonia de Narayama. Mesure la capacité institutionnelle à des transferts intergénérationnels durables, sans endettement public à long terme. Il est opérationnalisé par le Fator_Alocativo et rapporté par le Phare Institutionnel.",
        "zh": "楢山五角花的支柱3。衡量在没有长期公共债务的情况下进行可持续代际转移的制度能力。由Fator_Alocativo落实，并通过制度灯塔（Farol Institucional）报告。",
    },
    {
        "termo": "NSII (Índice de Sustentabilidade Institucional)", "resumido": False,
        "pt": "Pilar 4 da Pentagonia de Narayama. Mede a qualidade institucional, o ideário cultural e a capacidade de execução do Pacto, incluindo redes de cooperação e transmissão cultural entre gerações. Entra no IES.",
        "en": "Pillar 4 of the Narayama Pentagonia. Measures institutional quality, the cultural ideary and the capacity to execute the Pact, including cooperation networks and cultural transmission across generations. Enters the IES.",
        "es": "Pilar 4 de la Pentagonia de Narayama. Mide la calidad institucional, el ideario cultural y la capacidad de ejecución del Pacto, incluidas las redes de cooperación y la transmisión cultural entre generaciones. Entra en el IES.",
        "ja": "ナラヤマ・ペンタゴニアの柱4。制度の質、文化的理念、協約を実行する能力を測定し、世代間の協力ネットワークと文化の継承を含む。IESに入る。",
        "ko": "나라야마 펜타고니아의 기둥 4. 제도의 질, 문화적 이념, 협약 이행 역량을 측정하며 세대 간 협력 네트워크와 문화 전달을 포함. IES에 들어감.",
        "it": "Pilastro 4 della Pentagonia di Narayama. Misura la qualità istituzionale, l'ideario culturale e la capacità di esecuzione del Patto, comprese le reti di cooperazione e la trasmissione culturale tra generazioni. Entra nell'IES.",
        "fi": "Narayaman Pentagonian pilari 4. Mittaa institutionaalista laatua, kulttuurista aatemaailmaa ja sopimuksen toteuttamiskykyä, mukaan lukien yhteistyöverkostot ja kulttuurin siirtyminen sukupolvien välillä. Kuuluu IES:iin.",
        "fr": "Pilier 4 de la Pentagonia de Narayama. Mesure la qualité institutionnelle, l'idéaire culturel et la capacité d'exécution du Pacte, y compris les réseaux de coopération et la transmission culturelle entre générations. Entre dans l'IES.",
        "zh": "楢山五角花的支柱4。衡量制度质量、文化理念和执行公约的能力，包括世代间的合作网络与文化传承。纳入IES。",
    },
    {
        "termo": "NGIO (Índice de Glocalização e Soberania)", "resumido": False,
        "pt": "Pilar 5 da Pentagonia de Narayama. Mede a autonomia produtiva local, a soberania alimentar e a resiliência das cadeias de valor. É operacionalizado pelo Fator L.",
        "en": "Pillar 5 of the Narayama Pentagonia. Measures local productive autonomy, food sovereignty and the resilience of value chains. It is operationalized by the L Factor.",
        "es": "Pilar 5 de la Pentagonia de Narayama. Mide la autonomía productiva local, la soberanía alimentaria y la resiliencia de las cadenas de valor. Se operacionaliza con el Factor L.",
        "ja": "ナラヤマ・ペンタゴニアの柱5。地域の生産的自律性、食料主権、バリューチェーンの強靭性を測定。Lファクターで運用化される。",
        "ko": "나라야마 펜타고니아의 기둥 5. 지역 생산 자율성, 식량 주권, 가치사슬의 회복력을 측정. L 요소로 구현됨.",
        "it": "Pilastro 5 della Pentagonia di Narayama. Misura l'autonomia produttiva locale, la sovranità alimentare e la resilienza delle catene del valore. È operazionalizzato dal Fattore L.",
        "fi": "Narayaman Pentagonian pilari 5. Mittaa paikallista tuotannollista autonomiaa, ruokasuvereniteettia ja arvoketjujen vastustuskykyä. Se operationalisoidaan L-tekijällä.",
        "fr": "Pilier 5 de la Pentagonia de Narayama. Mesure l'autonomie productive locale, la souveraineté alimentaire et la résilience des chaînes de valeur. Il est opérationnalisé par le Facteur L.",
        "zh": "楢山五角花的支柱5。衡量本地生产自主性、粮食主权和价值链的韧性。由L因子落实。",
    },
    {
        "termo": "L (Fator de Glocalização)", "resumido": False,
        "pt": "Operacionalização escalar do NGIO, usada no EIS e no IES. Combina retenção local de valor (G), autonomia alimentar (A), densidade nutricional (D), arquitetura urbana 3-30-300 (T) e ciclo hídrico (1 − R). L ≤ 1 é penalização.",
        "en": "The scalar operationalization of the NGIO, used in the EIS and the IES. Combines local retention of value (G), food autonomy (A), nutritional density (D), 3-30-300 urban architecture (T) and water cycle (1 − R). L ≤ 1 is a penalization.",
        "es": "Operacionalización escalar del NGIO, usada en la EIS y en el IES. Combina retención local de valor (G), autonomía alimentaria (A), densidad nutricional (D), arquitectura urbana 3-30-300 (T) y ciclo hídrico (1 − R). L ≤ 1 es penalización.",
        "ja": "NGIOのスカラー運用化で、EISとIESで使われる。地域での価値保持（G）、食料自律（A）、栄養密度（D）、3-30-300都市構造（T）、水循環（1 − R）を組み合わせる。L ≤ 1はペナルティ。",
        "ko": "NGIO의 스칼라 구현으로 EIS와 IES에서 사용됨. 지역 내 가치 보유(G), 식량 자율성(A), 영양 밀도(D), 3-30-300 도시 구조(T), 물 순환(1 − R)을 결합. L ≤ 1은 감점.",
        "it": "Operazionalizzazione scalare dell'NGIO, usata nell'EIS e nell'IES. Combina ritenzione locale di valore (G), autonomia alimentare (A), densità nutrizionale (D), architettura urbana 3-30-300 (T) e ciclo idrico (1 − R). L ≤ 1 è penalizzazione.",
        "fi": "NGIO:n skalaarinen operationalisointi, jota käytetään EIS:ssä ja IES:ssä. Yhdistää arvon paikallisen pysymisen (G), ruoka-autonomian (A), ravintotiheyden (D), 3-30-300-kaupunkirakenteen (T) ja vesikierron (1 − R). L ≤ 1 on rangaistus.",
        "fr": "L'opérationnalisation scalaire du NGIO, utilisée dans l'EIS et l'IES. Combine rétention locale de valeur (G), autonomie alimentaire (A), densité nutritionnelle (D), architecture urbaine 3-30-300 (T) et cycle de l'eau (1 − R). L ≤ 1 est une pénalisation.",
        "zh": "NGIO的标量化落实，用于EIS和IES。结合本地价值留存（G）、粮食自主（A）、营养密度（D）、3-30-300城市结构（T）和水循环（1 − R）。L ≤ 1为惩罚性。",
    },
    {
        "termo": "Oikobionomia", "resumido": False,
        "pt": "Neologismo formado por Oikos (casa), Bios (vida) e Nomos (organização, administração): a administração sistêmica da casa da vida. Fundamento conceitual que reconhece e investiga a unidade funcional entre a organização econômica das sociedades humanas e os processos ecológicos que sustentam a vida.",
        "en": "A neologism formed from Oikos (house), Bios (life) and Nomos (organization, administration): the systemic administration of the house of life. The conceptual foundation that recognizes and investigates the functional unity between the economic organization of human societies and the ecological processes that sustain life.",
        "es": "Neologismo formado por Oikos (casa), Bios (vida) y Nomos (organización, administración): la administración sistémica de la casa de la vida. Fundamento conceptual que reconoce e investiga la unidad funcional entre la organización económica de las sociedades humanas y los procesos ecológicos que sustentan la vida.",
        "ja": "Oikos（家）、Bios（生命）、Nomos（組織・管理）からなる造語：生命の家のシステム的管理。人間社会の経済的組織と、生命を支える生態学的プロセスとの機能的統一を認識し探究する概念的基礎。",
        "ko": "Oikos(집), Bios(생명), Nomos(조직·관리)로 이루어진 신조어: 생명의 집에 대한 체계적 관리. 인간 사회의 경제적 조직과 생명을 지탱하는 생태적 과정 사이의 기능적 통일을 인식하고 탐구하는 개념적 토대.",
        "it": "Neologismo formato da Oikos (casa), Bios (vita) e Nomos (organizzazione, amministrazione): l'amministrazione sistemica della casa della vita. Fondamento concettuale che riconosce e indaga l'unità funzionale tra l'organizzazione economica delle società umane e i processi ecologici che sostengono la vita.",
        "fi": "Uudissana, joka muodostuu sanoista Oikos (koti), Bios (elämä) ja Nomos (organisointi, hallinta): elämän kodin systeeminen hallinta. Käsitteellinen perusta, joka tunnistaa ja tutkii ihmisyhteiskuntien taloudellisen organisoitumisen ja elämää ylläpitävien ekologisten prosessien toiminnallista yhtenäisyyttä.",
        "fr": "Néologisme formé de Oikos (maison), Bios (vie) et Nomos (organisation, administration) : l'administration systémique de la maison de la vie. Fondement conceptuel qui reconnaît et étudie l'unité fonctionnelle entre l'organisation économique des sociétés humaines et les processus écologiques qui soutiennent la vie.",
        "zh": "由Oikos（家）、Bios（生命）和Nomos（组织、管理）构成的新词：对生命之家的系统性管理。这一概念基础承认并研究人类社会的经济组织与维系生命的生态过程之间的功能统一。",
    },
    {
        "termo": "Oikostasia", "resumido": False,
        "pt": "Campo de investigação dos efeitos sistêmicos e das transformações decorrentes da interação entre a economia humana e a economia natural.",
        "en": "The field of investigation of the systemic effects and transformations arising from the interaction between the human economy and the natural economy.",
        "es": "Campo de investigación de los efectos sistémicos y de las transformaciones derivadas de la interacción entre la economía humana y la economía natural.",
        "ja": "人間の経済と自然の経済との相互作用から生じるシステム的効果と変容を探究する分野。",
        "ko": "인간 경제와 자연 경제의 상호작용에서 비롯되는 체계적 효과와 변형을 탐구하는 분야.",
        "it": "Campo di indagine degli effetti sistemici e delle trasformazioni derivanti dall'interazione tra l'economia umana e l'economia naturale.",
        "fi": "Tutkimusala, joka käsittelee ihmistalouden ja luonnon talouden vuorovaikutuksesta syntyviä systeemisiä vaikutuksia ja muutoksia.",
        "fr": "Champ d'étude des effets systémiques et des transformations issus de l'interaction entre l'économie humaine et l'économie naturelle.",
        "zh": "研究人类经济与自然经济相互作用所产生的系统性效应与转变的领域。",
    },
    {
        "termo": "Glocalização", "resumido": False,
        "pt": "Princípio de organização da presença humana no planeta: a ação local deve ser compreendida dentro de seus efeitos globais. Atravessa todas as dimensões da Pentagonia.",
        "en": "A principle of organization of human presence on the planet: local action must be understood within its global effects. It crosses all the dimensions of the Pentagonia.",
        "es": "Principio de organización de la presencia humana en el planeta: la acción local debe entenderse dentro de sus efectos globales. Atraviesa todas las dimensiones de la Pentagonia.",
        "ja": "地球上の人間の存在を組織する原則：地域の行動は、そのグローバルな影響の中で理解されなければならない。ペンタゴニアのすべての次元を貫く。",
        "ko": "지구상의 인간 존재를 조직하는 원칙: 지역의 행동은 그것이 미치는 전 지구적 영향 속에서 이해되어야 함. 펜타고니아의 모든 차원을 가로지름.",
        "it": "Principio di organizzazione della presenza umana sul pianeta: l'azione locale va compresa all'interno dei suoi effetti globali. Attraversa tutte le dimensioni della Pentagonia.",
        "fi": "Ihmisen läsnäolon organisoimisen periaate planeetalla: paikallinen toiminta on ymmärrettävä sen globaalien vaikutusten kautta. Läpäisee kaikki Pentagonian ulottuvuudet.",
        "fr": "Principe d'organisation de la présence humaine sur la planète : l'action locale doit être comprise dans ses effets globaux. Il traverse toutes les dimensions de la Pentagonia.",
        "zh": "组织人类在地球上存在的原则：本地行动必须放在其全球影响中加以理解。贯穿五角花的所有维度。",
    },
    {
        "termo": "Homem Oikobionomius", "resumido": False,
        "pt": "Figura conceitual do ser humano compreendido simultaneamente como agente econômico e ambiental: participa de fluxos de energia e matéria, utiliza recursos, gera resíduos e tem responsabilidade sobre os efeitos de suas atividades.",
        "en": "The conceptual figure of the human being understood simultaneously as an economic and environmental agent: takes part in flows of energy and matter, uses resources, generates waste and bears responsibility for the effects of his activities.",
        "es": "Figura conceptual del ser humano comprendido simultáneamente como agente económico y ambiental: participa en flujos de energía y materia, utiliza recursos, genera residuos y es responsable de los efectos de sus actividades.",
        "ja": "人間を経済的かつ環境的な主体として同時に捉える概念上の像：エネルギーと物質の流れに参加し、資源を利用し、廃棄物を生み、その活動の影響に責任を負う。",
        "ko": "인간을 경제적 행위자이자 환경적 행위자로 동시에 이해하는 개념적 형상: 에너지와 물질의 흐름에 참여하고, 자원을 사용하며, 폐기물을 만들고, 자신의 활동이 미치는 영향에 책임을 짐.",
        "it": "Figura concettuale dell'essere umano inteso simultaneamente come agente economico e ambientale: partecipa ai flussi di energia e materia, utilizza risorse, genera rifiuti e ha responsabilità sugli effetti delle sue attività.",
        "fi": "Käsitteellinen hahmo ihmisestä, joka ymmärretään samanaikaisesti taloudelliseksi ja ympäristölliseksi toimijaksi: osallistuu energian ja aineen virtoihin, käyttää resursseja, tuottaa jätettä ja vastaa toimintansa vaikutuksista.",
        "fr": "La figure conceptuelle de l'être humain compris simultanément comme agent économique et environnemental : il participe aux flux d'énergie et de matière, utilise des ressources, génère des déchets et est responsable des effets de ses activités.",
        "zh": "将人同时理解为经济与环境行为者的概念形象：参与能量与物质的流动，使用资源，产生废弃物，并对其活动的影响负责。",
    },
    {
        "termo": "NIH (Natural Health Index)", "resumido": False,
        "pt": "Indicador da integridade biológica/reprodutiva da população produtiva, alimentado por dados FAO/UNEP/WHO/IHME. Componente do Fator L (NGIO); não é um pilar independente.",
        "en": "An indicator of the productive population's biological/reproductive integrity, fed by FAO/UNEP/WHO/IHME data. A component of the L Factor (NGIO); not an independent pillar.",
        "es": "Indicador de la integridad biológica/reproductiva de la población productiva, alimentado por datos de la FAO/PNUMA/OMS/IHME. Componente del Factor L (NGIO); no es un pilar independiente.",
        "ja": "FAO/UNEP/WHO/IHMEのデータに基づく、生産人口の生物学的・生殖的健全性の指標。Lファクター（NGIO）の構成要素であり、独立した柱ではない。",
        "ko": "FAO/UNEP/WHO/IHME 데이터를 기반으로 하는 생산 인구의 생물학적/생식적 건전성 지표. L 요소(NGIO)의 구성 요소이며 독립된 기둥이 아님.",
        "it": "Indicatore dell'integrità biologica/riproduttiva della popolazione produttiva, alimentato da dati FAO/UNEP/WHO/IHME. Componente del Fattore L (NGIO); non è un pilastro indipendente.",
        "fi": "Tuottavan väestön biologisen/lisääntymisterveyden eheyden indikaattori, jota ruokkivat FAO/UNEP/WHO/IHME-tiedot. L-tekijän (NGIO) osa; ei itsenäinen pilari.",
        "fr": "Un indicateur de l'intégrité biologique/reproductive de la population productive, alimenté par les données FAO/UNEP/OMS/IHME. Composante du Facteur L (NGIO) ; ce n'est pas un pilier indépendant.",
        "zh": "生产人口生物/生殖健康完整性的指标，数据来源于FAO/UNEP/WHO/IHME。属于L因子（NGIO）的组成部分，不是独立的支柱。",
    },
    {
        "termo": "EIS (Equação de Isonomia Sistêmica)", "resumido": False,
        "pt": "Fórmula que conecta o diagnóstico do N\\* à priorização de políticas: EIS = [I_HC(0-25)/C(65+)] × L × [1/(1+λ)]. Calculada no AINU.",
        "en": "The formula connecting the N\\* diagnosis to policy prioritization: EIS = [I_HC(0-25)/C(65+)] × L × [1/(1+λ)]. Calculated in AINU.",
        "es": "Fórmula que conecta el diagnóstico del N\\* con la priorización de políticas: EIS = [I_HC(0-25)/C(65+)] × L × [1/(1+λ)]. Calculada en el AINU.",
        "ja": "N\\*診断を政策優先順位付けに結びつける式：EIS = [I_HC(0-25)/C(65+)] × L × [1/(1+λ)]。AINUで算出。",
        "ko": "N\\* 진단을 정책 우선순위와 연결하는 공식: EIS = [I_HC(0-25)/C(65+)] × L × [1/(1+λ)]. AINU에서 계산됨.",
        "it": "Formula che collega la diagnosi dell'N\\* alla definizione delle priorità politiche: EIS = [I_HC(0-25)/C(65+)] × L × [1/(1+λ)]. Calcolata nell'AINU.",
        "fi": "Kaava, joka yhdistää N\\*-diagnoosin politiikan priorisointiin: EIS = [I_HC(0-25)/C(65+)] × L × [1/(1+λ)]. Lasketaan AINU:ssa.",
        "fr": "La formule reliant le diagnostic du N\\* à la priorisation des politiques : EIS = [I_HC(0-25)/C(65+)] × L × [1/(1+λ)]. Calculée dans l'AINU.",
        "zh": "将N\\*诊断与政策优先级相连接的公式：EIS = [I_HC(0-25)/C(65+)] × L × [1/(1+λ)]。在AINU中计算。",
    },
    {
        "termo": "IES (Índice de Equilíbrio Sistêmico)", "resumido": False,
        "pt": "Mede a condição estrutural de robustez do ambiente em que o N\\* opera: IES = L × (NGII × NCII × NSII)^(1/3). Objeto distinto da EIS. Calculado no AINU.",
        "en": "Measures the structural condition of robustness of the environment N\\* operates in: IES = L × (NGII × NCII × NSII)^(1/3). A distinct object from the EIS. Calculated in AINU.",
        "es": "Mide la condición estructural de robustez del entorno en que opera el N\\*: IES = L × (NGII × NCII × NSII)^(1/3). Objeto distinto de la EIS. Calculado en el AINU.",
        "ja": "N\\*が機能する環境の堅牢性という構造的条件を測定：IES = L × (NGII × NCII × NSII)^(1/3)。EISとは別の対象。AINUで算出。",
        "ko": "N\\*가 작동하는 환경의 견고성이라는 구조적 조건을 측정: IES = L × (NGII × NCII × NSII)^(1/3). EIS와는 다른 대상. AINU에서 계산됨.",
        "it": "Misura la condizione strutturale di robustezza dell'ambiente in cui opera l'N\\*: IES = L × (NGII × NCII × NSII)^(1/3). Oggetto distinto dall'EIS. Calcolato nell'AINU.",
        "fi": "Mittaa sen ympäristön rakenteellista vankkuutta, jossa N\\* toimii: IES = L × (NGII × NCII × NSII)^(1/3). Eri kohde kuin EIS. Lasketaan AINU:ssa.",
        "fr": "Mesure la condition structurelle de robustesse de l'environnement dans lequel opère le N\\* : IES = L × (NGII × NCII × NSII)^(1/3). Objet distinct de l'EIS. Calculé dans l'AINU.",
        "zh": "衡量N\\*所处环境稳健性的结构性条件：IES = L × (NGII × NCII × NSII)^(1/3)。与EIS是不同的对象。在AINU中计算。",
    },
    {
        "termo": "IVAT (Imposto sobre Valor Agregado Tecnológico)", "resumido": False,
        "pt": "Mecanismo de isometria competitiva e de correção de externalidade (não tarifa protecionista); receita direcionada prioritariamente ao Provedor Geracional com filhos. Calculado no AINU.",
        "en": "A mechanism of competitive isometry and externality correction (not a protectionist tariff); revenue directed primarily to the Generational Provider with children. Calculated in AINU.",
        "es": "Mecanismo de isometría competitiva y de corrección de externalidad (no arancel proteccionista); recaudación dirigida prioritariamente al Proveedor Generacional con hijos. Calculado en el AINU.",
        "ja": "競争的等長性と外部性是正のメカニズム（保護主義的関税ではない）；収入は主に子を持つ世代的プロバイダーに向けられる。AINUで算出。",
        "ko": "경쟁적 등척성과 외부성 보정 메커니즘(보호무역 관세가 아님); 수입은 우선적으로 자녀가 있는 세대 부양자에게 배분됨. AINU에서 계산됨.",
        "it": "Meccanismo di isometria competitiva e di correzione dell'esternalità (non una tariffa protezionistica); il gettito è destinato prioritariamente al Fornitore Generazionale con figli. Calcolato nell'AINU.",
        "fi": "Kilpailullisen isometrian ja ulkoisvaikutusten korjauksen mekanismi (ei protektionistinen tulli); tuotto ohjataan ensisijaisesti lapsia kasvattavalle sukupolvien huoltajalle. Lasketaan AINU:ssa.",
        "fr": "Un mécanisme d'isométrie compétitive et de correction d'externalité (pas un tarif protectionniste) ; les recettes sont dirigées en priorité vers le Pourvoyeur Générationnel ayant des enfants. Calculé dans l'AINU.",
        "zh": "竞争等距与外部性纠正机制（不是保护主义关税）；收入优先用于有子女的世代供养者。在AINU中计算。",
    },
    {
        "termo": "Hipótese de Sociopatia Sistêmica", "resumido": False,
        "pt": "Modelo segundo o qual a invisibilidade econômica da URSS gera atomização social, utilitarismo, narcisismo sistêmico e burnout crônico. Hipótese a testar, não conclusão.",
        "en": "The model whereby the URSS's economic invisibility generates social atomization, utilitarianism, systemic narcissism and chronic burnout. A testable hypothesis, not a conclusion.",
        "es": "Modelo según el cual la invisibilidad económica de la URSS genera atomización social, utilitarismo, narcisismo sistémico y burnout crónico. Hipótesis a probar, no conclusión.",
        "ja": "URSSの経済的不可視性が社会的原子化、功利主義、システム的ナルシシズム、慢性的燃え尽きを生むというモデル。検証すべき仮説であり、結論ではない。",
        "ko": "SRUS의 경제적 비가시성이 사회적 원자화, 공리주의, 체계적 나르시시즘, 만성 번아웃을 유발한다는 모델. 검증해야 할 가설이며 결론이 아님.",
        "it": "Modello secondo cui l'invisibilità economica della USRS genera atomizzazione sociale, utilitarismo, narcisismo sistemico e burnout cronico. Ipotesi da testare, non conclusione.",
        "fi": "Malli, jonka mukaan SRUS:n taloudellinen näkymättömyys synnyttää sosiaalista atomisoitumista, utilitarismia, systeemistä narsismia ja kroonista uupumusta. Testattava hypoteesi, ei johtopäätös.",
        "fr": "Le modèle selon lequel l'invisibilité économique de l'USRD génère atomisation sociale, utilitarisme, narcissisme systémique et épuisement chronique. Une hypothèse à tester, pas une conclusion.",
        "zh": "该模型认为SRUS的经济不可见性导致社会原子化、功利主义、系统性自恋和慢性倦怠。这是一个待检验的假设，而非结论。",
    },
    {
        "termo": "Oikoceno Civilizacional", "resumido": False,
        "pt": "Horizonte normativo em que a URSS é reconhecida como infraestrutura central da civilização — não uma conclusão antecipada, mas um horizonte pra onde a evidência aponta.",
        "en": "The normative horizon in which the URSS/SRUS is recognized as the civilization's central infrastructure — not a foregone conclusion, but a horizon the evidence points toward.",
        "es": "Horizonte normativo en que la URSS es reconocida como infraestructura central de la civilización — no una conclusión anticipada, sino un horizonte hacia donde apunta la evidencia.",
        "ja": "URSSが文明の中心的インフラとして認識される規範的地平 — 先取りされた結論ではなく、証拠が指し示す地平。",
        "ko": "SRUS가 문명의 중심 인프라로 인정되는 규범적 지평 — 미리 정해진 결론이 아니라 증거가 가리키는 지평.",
        "it": "Orizzonte normativo in cui la USRS è riconosciuta come infrastruttura centrale della civiltà — non una conclusione anticipata, ma un orizzonte verso cui punta l'evidenza.",
        "fi": "Normatiivinen horisontti, jossa SRUS tunnustetaan sivilisaation keskeiseksi infrastruktuuriksi — ei ennalta tehty johtopäätös, vaan horisontti johon todisteet viittaavat.",
        "fr": "L'horizon normatif dans lequel l'USRD est reconnue comme l'infrastructure centrale de la civilisation — pas une conclusion anticipée, mais un horizon vers lequel pointent les données.",
        "zh": "SRUS被承认为文明核心基础设施的规范性愿景——这不是预设的结论，而是证据所指向的方向。",
    },
    {
        "termo": "Pacto Ético-Geracional", "resumido": False,
        "pt": "Contrato civilizacional implícito: cada geração investe na próxima e cuida da anterior. O IVAT é o mecanismo proposto pra operacionalizar esse pacto.",
        "en": "The implicit civilizational contract: each generation invests in the next and cares for the previous one. The IVAT is the proposed mechanism to operationalize this pact.",
        "es": "Contrato civilizacional implícito: cada generación invierte en la siguiente y cuida a la anterior. El IVAT es el mecanismo propuesto para operacionalizar este pacto.",
        "ja": "暗黙の文明契約：各世代は次の世代に投資し、前の世代を世話する。IVATはこの協定を実行するために提案されたメカニズムである。",
        "ko": "암묵적인 문명 계약: 각 세대는 다음 세대에 투자하고 이전 세대를 돌본다. IVAT는 이 협약을 실행하기 위해 제안된 메커니즘.",
        "it": "Contratto civilizzazionale implicito: ogni generazione investe nella successiva e si prende cura della precedente. L'IVAT è il meccanismo proposto per operazionalizzare questo patto.",
        "fi": "Implisiittinen sivilisaatiosopimus: jokainen sukupolvi investoi seuraavaan ja huolehtii edellisestä. IVAT on ehdotettu mekanismi tämän sopimuksen toteuttamiseksi.",
        "fr": "Le contrat civilisationnel implicite : chaque génération investit dans la suivante et prend soin de la précédente. L'IVAT est le mécanisme proposé pour opérationnaliser ce pacte.",
        "zh": "隐性的文明契约：每一代人投资于下一代，并照顾上一代。IVAT是拟议用于实施该契约的机制。",
    },
    {
        "termo": "OLG (Overlapping Generations Model)", "resumido": False,
        "pt": "Modelo macroeconômico de gerações sobrepostas (Samuelson, Diamond), usado nesta tese independente pra simulações até 2070. Não implementado neste projeto.",
        "en": "The overlapping-generations macroeconomic model (Samuelson, Diamond), used in this independent thesis for simulations to 2070. Not implemented in this project.",
        "es": "Modelo macroeconómico de generaciones superpuestas (Samuelson, Diamond), usado en esta tesis independiente para simulaciones hasta 2070. No implementado en este proyecto.",
        "ja": "重複世代マクロ経済モデル（サミュエルソン、ダイアモンド）、本独立論文では2070年までのシミュレーションに使用。本プロジェクトでは未実装。",
        "ko": "중첩세대 거시경제 모델(Samuelson, Diamond), 이 독립 논문에서는 2070년까지의 시뮬레이션에 사용됨. 이 프로젝트에서는 구현되지 않음.",
        "it": "Modello macroeconomico a generazioni sovrapposte (Samuelson, Diamond), usato in questa tesi indipendente per simulazioni fino al 2070. Non implementato in questo progetto.",
        "fi": "Päällekkäisten sukupolvien makrotaloudellinen malli (Samuelson, Diamond), jota käytetään tässä tutkimuksessa simulaatioihin vuoteen 2070 asti. Ei toteutettu tässä projektissa.",
        "fr": "Le modèle macroéconomique à générations imbriquées (Samuelson, Diamond), utilisé dans cette thèse indépendante pour des simulations jusqu'en 2070. Non implémenté dans ce projet.",
        "zh": "世代交叠宏观经济模型（Samuelson, Diamond），本独立论文用于模拟至2070年的情景。本项目尚未实现。",
    },
    {
        "termo": "RRE (Reserva Reprodutiva Estrutural)", "resumido": False,
        "pt": "Instrumento complementar pra países em PEC avançado. Mede o estoque residual de capacidade reprodutiva ainda disponível. Não implementado neste projeto.",
        "en": "A complementary instrument for countries in advanced PEC. Measures the residual reproductive capacity still available. Not implemented in this project.",
        "es": "Instrumento complementario para países en PEC avanzado. Mide el stock residual de capacidad reproductiva aún disponible. No implementado en este proyecto.",
        "ja": "進行したPECにある国々のための補完的な手段。まだ利用可能な残存する生殖能力の在庫を測定。本プロジェクトでは未実装。",
        "ko": "진행된 PEC 상태의 국가를 위한 보완적 도구. 아직 사용 가능한 잔여 생식 능력을 측정. 이 프로젝트에서는 구현되지 않음.",
        "it": "Strumento complementare per paesi in PEC avanzato. Misura lo stock residuo di capacità riproduttiva ancora disponibile. Non implementato in questo progetto.",
        "fi": "Täydentävä väline pitkälle edenneen PEC:n maille. Mittaa vielä käytettävissä olevaa jäljellä olevaa lisääntymiskykyä. Ei toteutettu tässä projektissa.",
        "fr": "Un instrument complémentaire pour les pays en PEC avancé. Mesure le stock résiduel de capacité reproductive encore disponible. Non implémenté dans ce projet.",
        "zh": "适用于晚期PEC国家的补充工具。衡量仍可用的剩余生育能力储备。本项目尚未实现。",
    },
]


T.update(UI_URSS)


def t(chave: str, lang: str, **fmt) -> str:
    """Busca o texto traduzido; cai em PT se faltar, nunca quebra."""
    entrada = T.get(chave)
    if not entrada:
        return chave
    texto = entrada.get(lang) or entrada.get(IDIOMA_PADRAO) or chave
    if fmt:
        try:
            return texto.format(**fmt)
        except (KeyError, IndexError):
            return texto
    return texto


def nome_pais(codigo: str, lang: str) -> str:
    entrada = NOMES_PAISES.get(codigo)
    if not entrada:
        return codigo
    return entrada.get(lang) or entrada.get(IDIOMA_PADRAO) or codigo


def nome_zona(zona_pt: str, lang: str) -> str:
    entrada = ZONAS.get(zona_pt)
    if not entrada:
        return zona_pt
    return entrada.get(lang) or entrada.get(IDIOMA_PADRAO) or zona_pt


def nome_regiao(regiao_pt: str, lang: str) -> str:
    entrada = REGIOES.get(regiao_pt)
    if not entrada:
        return regiao_pt
    return entrada.get(lang) or entrada.get(IDIOMA_PADRAO) or regiao_pt


def sufixo_milhoes(lang: str) -> str:
    return SUFIXO_MILHOES.get(lang, SUFIXO_MILHOES[IDIOMA_PADRAO])


def sem_dado(lang: str) -> str:
    return SEM_DADO.get(lang, SEM_DADO[IDIOMA_PADRAO])


def idioma_atual() -> str:
    lang = st.query_params.get("lang", IDIOMA_PADRAO)
    return lang if lang in IDIOMAS else IDIOMA_PADRAO


def seletor_idioma() -> str:
    """Barra superior com o seletor de idioma — PT é o padrão/fonte."""
    atual = idioma_atual()
    codigos = list(IDIOMAS.keys())
    _, coluna_seletor = st.columns([5, 2])
    with coluna_seletor:
        escolhido = st.selectbox(
            "🌐",
            codigos,
            index=codigos.index(atual),
            format_func=lambda c: IDIOMAS[c],
            label_visibility="collapsed",
            key="seletor_idioma_topo",
        )
    if escolhido != atual:
        st.query_params["lang"] = escolhido
        st.rerun()
    return escolhido


GLOSSARIO += verbetes_app()


def glossario_termo(entrada: dict, lang: str) -> str:
    """Nome do termo de uma entrada do GLOSSARIO — constante (acrônimo) ou
    traduzido via ZONAS quando a entrada é uma das 5 zonas do N\\*."""
    if entrada.get("termo") is not None:
        return entrada["termo"]
    if entrada.get("termos"):
        return entrada["termos"].get(lang) or entrada["termos"][IDIOMA_PADRAO]
    return nome_zona(entrada["nome_zona"], lang)


def glossario_descricao(entrada: dict, lang: str) -> str:
    return entrada.get(lang) or entrada.get(IDIOMA_PADRAO) or ""


def glossario_markdown(lang: str, apenas_resumido: bool = False) -> str:
    """Monta o Glossário inteiro (ou só os termos 'resumido') em markdown."""
    linhas = []
    for entrada in GLOSSARIO:
        if apenas_resumido and not entrada.get("resumido"):
            continue
        termo = glossario_termo(entrada, lang)
        descricao = glossario_descricao(entrada, lang)
        linhas.append(f"**{termo}** — {descricao}")
    return "\n\n".join(linhas)

# P_tendência, P_eq e P_2.1: a tendência mantida e a volta a 2,1 (regra do autor, 29/12/2026), nos 9 idiomas
from src.i18n_tendencia import IDIOMAS as _IDT, P_21, P_EQ, P_TEND, RESUMO as _RESUMO  # noqa: E402

for _e in GLOSSARIO:
    _novo = {"P_tendência": P_TEND, "P_eq": P_EQ, "P_2.1 / P_conv": P_21}.get(_e["termo"])
    if _novo:
        _e.update(zip(_IDT, _novo))
T["projecoes_resumo_curto"] = dict(zip(_IDT, _RESUMO))
