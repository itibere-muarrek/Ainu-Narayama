"""
Gera as páginas indexáveis do Índice de Narayama (N*) e do Framework Narayama no ainu.systems (PT e /en/).

Por quê: na home, "Pesquisa" e "Framework" são âncoras (#) de uma página única, que o Google não mostra como resultados
separados. Estas páginas dão a cada tema uma URL própria, com título, descrição, hreflang e dados estruturados.

Saídas:
  landing/ainu-systems/indice-narayama/index.html  (+ en/index.html)   metodologia do N*, zonas e tabela dos 30 países
  landing/ainu-systems/framework/index.html        (+ en/index.html)   Pentagonia de Narayama: os 5 pilares e os índices
  landing/ainu-systems/sitemap.xml                 bloco entre <!-- CONCEITOS-BEGIN --> e <!-- CONCEITOS-END -->

Fontes do texto: definições do EcoPol v6 (Tabela V.I, V.II a V.VI, 11/12/2026) e as frases "N* em 30 segundos" da home;
valores: data/processed/n_index_2024.csv; zonas: src/config.py (LIMIARES_5_ZONAS_NORMALIZADOS); nomes: src/i18n.py.
O estado de cada pilar segue o que está implementado no repositório (ver docs/ivat_dicionario.md e docs/definitions.md).
Rodar da raiz do repositório depois de regerar o n_index_2024.csv:  python scripts/gerar_paginas_conceitos.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from datetime import date
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.config import LIMIARES_5_ZONAS_NORMALIZADOS as LIM  # noqa: E402
from src.i18n import nome_pais, nome_zona  # noqa: E402

SITE = RAIZ / "landing" / "ainu-systems"
BASE = "https://ainu.systems"
HOJE = date(2026, 12, 20)
AUTOR = "Itiberê L. G. C. Muarrek"
GITHUB = "https://github.com/itibere-muarrek/Ainu-Narayama/blob/main"
from src.registro_n import como_dataframe  # noqa: E402
CSV_N = RAIZ / "data" / "processed" / "n_index_2024.csv"

ZONAS = [  # (nome PT do pipeline, faixa do N*)
    ("Colapso de Narayama (PEC)", f"< {LIM['pec']:.2f}"),
    ("Tensão Acelerada", f"{LIM['pec']:.2f} – {LIM['tensao_acelerada']:.2f}"),
    ("Ponto de Equilíbrio Autossustentável (PEA)", f"{LIM['tensao_acelerada']:.2f} – {LIM['pea']:.2f}"),
    ("Tensão Populacional", f"{LIM['pea']:.2f} – {LIM['tensao_populacional']:.2f}"),
    ("Saturação por Excesso de Contingente (PEEC)", f"≥ {LIM['tensao_populacional']:.2f}"),
]
FAROL = {"+": "+", "n": "n", "-": "−"}

CSS = """
    :root { --ink:#0D1B2A; --ink-soft:#3D5166; --sky:#1B6CA8; --glow:#6E92A8; --paper:#F7F9FB; --divider:#D8E4EE; --white:#FFFFFF;
            --f-body:'Inter', system-ui, sans-serif; --f-mono:'JetBrains Mono','Courier New',monospace; }
    * { box-sizing: border-box; }
    body { margin:0; font-family:var(--f-body); color:var(--ink); background:var(--paper); line-height:1.65; }
    nav { position:sticky; top:0; z-index:5; background:var(--white); border-bottom:1px solid var(--divider); display:flex; align-items:center; justify-content:space-between; padding:.7rem 1.2rem; }
    .nav-logo { font-family:var(--f-mono); letter-spacing:.14em; font-size:.8rem; color:var(--sky); text-decoration:none; }
    .nav-right a { font-size:.85rem; color:var(--ink-soft); text-decoration:none; margin-left:1rem; }
    .nav-right a:hover { color:var(--sky); }
    main { max-width:900px; margin:0 auto; padding:2rem 1.2rem 3rem; }
    .eyebrow { font-family:var(--f-mono); font-size:.72rem; letter-spacing:.14em; text-transform:uppercase; color:var(--glow); margin:0; }
    h1 { font-size:clamp(1.6rem,4vw,2.2rem); line-height:1.25; margin:.4rem 0 .8rem; }
    h2 { font-size:1.2rem; margin:2.2rem 0 .5rem; padding-top:1rem; border-top:1px solid var(--divider); }
    p, li { color:var(--ink-soft); }
    .lead { font-size:1.05rem; color:var(--ink); }
    .aviso { background:#EAF2F9; border-left:4px solid var(--sky); padding:.7rem 1rem; border-radius:6px; margin:1.2rem 0; color:var(--ink); font-size:.92rem; }
    .formula { font-family:var(--f-mono); font-size:.9rem; background:var(--white); border:1px solid var(--divider); border-radius:6px; padding:.8rem 1rem; color:var(--ink); overflow-x:auto; }
    .tw { overflow-x:auto; margin:.6rem 0 1rem; }
    table { border-collapse:collapse; width:100%; font-size:.88rem; background:var(--white); }
    th, td { border:1px solid var(--divider); padding:.45rem .6rem; text-align:left; vertical-align:top; }
    th { background:#173F2A; color:#fff; font-weight:600; }
    td.num { text-align:right; font-family:var(--f-mono); }
    tbody tr:nth-child(even) td { background:#F6F9FB; }
    .z { display:inline-block; width:.8rem; height:.8rem; border-radius:2px; margin-right:.4rem; vertical-align:middle; border:1px solid #0001; }
    a { color:var(--sky); }
    .nota { font-size:.88rem; }
    footer { max-width:900px; margin:0 auto; padding:0 1.2rem 3rem; font-size:.85rem; color:var(--ink-soft); }
"""
COR = {"Colapso de Narayama (PEC)": "#f5c2c7", "Tensão Acelerada": "#ffdba8", "Ponto de Equilíbrio Autossustentável (PEA)": "#cfe2ff",
       "Tensão Populacional": "#fff3cd", "Saturação por Excesso de Contingente (PEEC)": "#ffd60a"}


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def url(slug: str, lang: str) -> str:
    return f"{BASE}/{slug}/" + ("en/" if lang == "en" else "")


def moldura(slug: str, lang: str, titulo: str, descricao: str, ld: dict, corpo: str, nav_extra: str) -> str:
    raiz = "../../" if lang == "en" else "../"
    outro = "pt" if lang == "en" else "en"
    link_outro = f"{raiz}{slug}/" + ("en/" if outro == "en" else "")
    q = "?lang=en" if lang == "en" else ""
    ld_txt = json.dumps(ld, ensure_ascii=False, indent=2).replace("</", "<\\/")
    rodape = {"pt": f"{AUTOR} · AINU.Systems Research (pesquisa independente) · Atualizado em {HOJE:%d/%m/%Y}.",
              "en": f"{AUTOR} · AINU.Systems Research (independent research) · Updated {HOJE:%d %b %Y}. "
                    "English text translated from the Portuguese original."}[lang]
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(titulo)}</title>
  <meta name="description" content="{esc(descricao)}">
  <meta name="robots" content="index, follow">
  <link rel="icon" type="image/png" href="{raiz}Ainu.png">
  <link rel="canonical" href="{url(slug, lang)}">
  <link rel="alternate" hreflang="pt" href="{url(slug, 'pt')}">
  <link rel="alternate" hreflang="en" href="{url(slug, 'en')}">
  <link rel="alternate" hreflang="x-default" href="{url(slug, 'en')}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{url(slug, lang)}">
  <meta property="og:title" content="{esc(titulo)}">
  <meta property="og:description" content="{esc(descricao)}">
  <meta property="og:image" content="{BASE}/og-image.jpg">
  <script type="application/ld+json">
{ld_txt}
  </script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');{CSS}  </style>
</head>
<body>
<nav>
  <a class="nav-logo" href="{raiz}{q}">AINU.SYSTEMS</a>
  <div class="nav-right">
    {nav_extra.format(raiz=raiz, en='en/' if lang == 'en' else '')}
    <a href="{link_outro}" hreflang="{outro}" lang="{outro}">{'Ler em português' if lang == 'en' else 'Read in English'}</a>
  </div>
</nav>
<main>
{corpo}
</main>
<footer><p>{esc(rodape)} <a href="{raiz}{q}">ainu.systems</a></p></footer>
</body>
</html>
"""


# ───────────────────────────── /indice-narayama/ ─────────────────────────────

TXT_N = {
    "pt": {
        "titulo": "Índice de Narayama Sistêmico (N*): metodologia, zonas e valores de 30 países | AINU.Systems",
        "desc": "O N* mede se uma sociedade renova suas gerações: estrutura etária, nascimentos frente a mortes e variação da "
                "fecundidade em 25 anos. Fórmula, cinco zonas e o N*_Obs 2024 de 30 países (UN WPP 2024).",
        "h1": "Índice de Narayama Sistêmico (N*)",
        "lead": "Leitura da condição geracional das sociedades, a partir de dados oficiais.",
        "o_que": ["<strong>O que mede:</strong> se uma sociedade renova suas gerações. Combina a razão entre quem forma o futuro e quem já cumpriu o ciclo, os nascimentos frente às mortes e a variação da fecundidade em 25 anos.",
                  "<strong>Como ler:</strong> não é “quanto maior, melhor”. A faixa de equilíbrio vai de 0,90 a 1,40; abaixo, a base geracional encolhe; acima, cresce além do que a sociedade consegue absorver.",
                  "<strong>Limites:</strong> é o valor observado, sem ajustes, e as zonas são provisórias: em vários países mudam com pequenas escolhas (teste F4). Não é previsão."],
        "h_formula": "Fórmula",
        "formula_txt": "O N* combina duas medidas demográficas da mesma natureza, uma de estoque e uma de trajetória, e tira a raiz quadrada do produto, de modo que N* = 1 é o ponto fixo da reposição.",
        "comp": ["<strong>NGII_Obs (estoque):</strong> força reprodutiva endógena no momento presente. Pop_Base é a coorte formadora e Pop_Topo a coorte que já cumpriu o ciclo, com cortes etários definidos pelo perfil estrutural de cada país.",
                 "<strong>Fator_Geracional (trajetória):</strong> direção do movimento geracional num ciclo de 25 anos. Acima de 1, a fecundidade melhorou em relação à geração anterior; abaixo de 1, piorou."],
        "h_zonas": "As cinco zonas", "zona": "Zona", "faixa": "Faixa do N*",
        "zonas_nota": "Zonas provisórias: o teste F4 do protocolo PQDF-N* mostrou que a ordenação dos países é estável, mas a zona de vários deles muda com pequenas escolhas de especificação.",
        "h_tabela": "N*_Obs 2024 dos 30 países", "pais": "País", "farol": "Farol",
        "tabela_nota": "Valor observado (N*_Obs), sem ajustes, calculado das fontes oficiais (UN World Population Prospects 2024, variante média). "
                       "Farol: sinal do Fator_Alocativo (prioridade entre a coorte formadora e a idosa, por proxy de perfis NTA): "
                       "+ favorece a coorte formadora, n neutro, − favorece a coorte idosa, s/d sem perfil NTA (9 países).",
        "dados": "Dados (CSV)", "testes": "Testes do protocolo PQDF-N*",
        "h_mais": "Para saber mais",
        "mais": [("papers/indice-narayama/", "Paper: Por que o Índice Narayama?"), ("framework/", "Framework Narayama: os cinco pilares"),
                 ("https://narayama.live", "Narayama.live, observatório público do N*")],
        "sd": "s/d",
    },
    "en": {
        "titulo": "Narayama Systemic Index (N*): methodology, zones and values for 30 countries | AINU.Systems",
        "desc": "N* measures whether a society renews its generations: age structure, births relative to deaths and the change "
                "in fertility over 25 years. Formula, five zones and the 2024 N*_Obs for 30 countries (UN WPP 2024).",
        "h1": "Narayama Systemic Index (N*)",
        "lead": "A reading of societies' generational condition, based on official data.",
        "o_que": ["<strong>What it measures:</strong> whether a society renews its generations. It combines the ratio between those who shape the future and those who have completed the cycle, births relative to deaths, and the change in fertility over 25 years.",
                  "<strong>How to read it:</strong> not “higher is better”. The equilibrium band runs from 0.90 to 1.40; below it, the generational base shrinks; above it, it grows beyond what society can absorb.",
                  "<strong>Limits:</strong> it is the observed value, with no adjustments, and the zones are provisional: for several countries they change with small choices (test F4). It is not a forecast."],
        "h_formula": "Formula",
        "formula_txt": "N* combines two demographic measures of the same nature, one of stock and one of trajectory, and takes the square root of the product, so that N* = 1 is the replacement fixed point.",
        "comp": ["<strong>NGII_Obs (stock):</strong> endogenous reproductive strength at present. Pop_Base is the formative cohort and Pop_Top the cohort that has completed the cycle, with age cut-offs set by each country's structural profile.",
                 "<strong>Generational Factor (trajectory):</strong> direction of generational change over a 25-year cycle. Above 1, fertility improved relative to the previous generation; below 1, it declined."],
        "h_zonas": "The five zones", "zona": "Zone", "faixa": "N* range",
        "zonas_nota": "Provisional zones: test F4 of the PQDF-N* protocol showed that the ranking of countries is stable, but the zone of several of them changes with small specification choices.",
        "h_tabela": "2024 N*_Obs for 30 countries", "pais": "Country", "farol": "Signal",
        "tabela_nota": "Observed value (N*_Obs), with no adjustments, computed from official sources (UN World Population Prospects 2024, medium variant). "
                       "Signal: sign of the Allocative Factor (priority between the formative and the elderly cohort, by an NTA-profile proxy): "
                       "+ favours the formative cohort, n neutral, − favours the elderly cohort, n/a no NTA profile (9 countries).",
        "dados": "Data (CSV)", "testes": "PQDF-N* protocol tests",
        "h_mais": "Further reading",
        "mais": [("papers/indice-narayama/en/", "Paper: Why the Narayama Index?"), ("framework/en/", "Narayama Framework: the five pillars"),
                 ("https://narayama.live/?lang=en", "Narayama.live, public N* observatory")],
        "sd": "n/a",
    },
}


def pagina_indice(lang: str) -> str:
    T = TXT_N[lang]
    raiz = "../../" if lang == "en" else "../"
    n = como_dataframe().sort_values("n_estrela", ascending=False)  # registro único do N*
    linhas = []
    for _, r in n.iterrows():
        zona = r["status"]
        nz = zona if lang == "pt" else nome_zona(zona, "en")
        far = FAROL.get(str(r["farol"]).strip(), T["sd"]) if pd.notna(r["farol"]) else T["sd"]
        valor = f"{r['n_estrela']:.2f}" if lang == "en" else f"{r['n_estrela']:.2f}".replace(".", ",")
        linhas.append(f'<tr><td>{esc(nome_pais(r["codigo"], lang))}</td><td class="num">{valor}</td>'
                      f'<td><span class="z" style="background:{COR.get(zona, "#eee")}"></span>{esc(nz)}</td><td class="num">{far}</td></tr>')
    zonas = "".join(f'<tr><td><span class="z" style="background:{COR[z]}"></span>{esc(z if lang == "pt" else nome_zona(z, "en"))}</td>'
                    f'<td class="num">{f if lang == "en" else f.replace(".", ",")}</td></tr>' for z, f in ZONAS)
    mais = "".join(f'<li><a href="{h if h.startswith("http") else raiz + h}">{esc(t)}</a></li>' for h, t in T["mais"])
    corpo = f"""  <article>
    <p class="eyebrow">AINU.Systems · N*</p>
    <h1>{T['h1']}</h1>
    <p class="lead">{T['lead']}</p>
    <ul>{''.join(f'<li>{x}</li>' for x in T['o_que'])}</ul>

    <h2>{T['h_formula']}</h2>
    <p>{T['formula_txt']}</p>
    <p class="formula">N* = √(NGII_Obs × Fator_Geracional)<br>NGII_Obs = (Pop_Base / Pop_Topo) × (Nascimentos / Óbitos)<br>Fator_Geracional = TFT(t) / TFT(t − 25)</p>
    <ul>{''.join(f'<li>{x}</li>' for x in T['comp'])}</ul>

    <h2>{T['h_zonas']}</h2>
    <div class="tw"><table><thead><tr><th>{T['zona']}</th><th>{T['faixa']}</th></tr></thead><tbody>{zonas}</tbody></table></div>
    <p class="nota">{T['zonas_nota']}</p>

    <h2>{T['h_tabela']}</h2>
    <div class="tw"><table><thead><tr><th>{T['pais']}</th><th>N*_Obs</th><th>{T['zona']}</th><th>{T['farol']}</th></tr></thead>
    <tbody>{''.join(linhas)}</tbody></table></div>
    <p class="nota">{T['tabela_nota']}</p>
    <p class="nota"><a href="{GITHUB}/data/processed/n_index_2024.csv">{T['dados']}</a> · <a href="{GITHUB}/docs/testes_pqdf_n_estrela.md">{T['testes']}</a></p>

    <h2>{T['h_mais']}</h2>
    <ul>{mais}</ul>
  </article>"""
    if lang == "en":
        corpo = corpo.replace("Fator_Geracional = TFT(t) / TFT(t − 25)", "Generational_Factor = TFR(t) / TFR(t − 25)") \
                     .replace("× Fator_Geracional)", "× Generational_Factor)").replace("(Nascimentos / Óbitos)", "(Births / Deaths)") \
                     .replace("Pop_Topo)", "Pop_Top)")
    ld = {"@context": "https://schema.org", "@type": "Dataset", "name": T["h1"] + " — N*_Obs 2024", "description": T["desc"],
          "url": url("indice-narayama", lang), "inLanguage": lang, "creator": {"@type": "Person", "name": AUTOR},
          "license": "https://creativecommons.org/licenses/by/4.0/", "temporalCoverage": "2024",
          "variableMeasured": ["N*_Obs", "NGII_Obs", "Fator_Geracional", "Fator_Alocativo"],
          "isBasedOn": "https://population.un.org/wpp/",
          "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv",
                           "contentUrl": "https://raw.githubusercontent.com/itibere-muarrek/Ainu-Narayama/main/data/processed/n_index_2024.csv"}}
    nav = '<a href="{raiz}framework/{en}">Framework</a>'
    return moldura("indice-narayama", lang, T["titulo"], T["desc"], ld, corpo, nav)


# ───────────────────────────── /framework/ ─────────────────────────────

PILARES = {  # sigla: (nome PT, nome EN, mede PT, mede EN, estado PT, estado EN)
    "NGII": ("Potência Geracional", "Generational Power",
             "A capacidade de reposição demográfica e de formação dos Descendentes.",
             "The capacity for demographic replacement and for forming the Descendants.",
             "Implementado: é o núcleo do N* (30 países).", "Implemented: it is the core of N* (30 countries)."),
    "NCII": ("Coesão Civilizacional Intergeracional", "Intergenerational Civilizational Cohesion",
             "A confiança institucional, a legitimidade do Pacto Ético-Geracional e o grau de atomização social: a condição de vontade para sustentar a URSS.",
             "Institutional trust, the legitimacy of the Ethical-Generational Pact and the degree of social atomisation: the condition of will to sustain the URSS.",
             "Calculado para 27 países (World Values Survey 7, EVS 2017 e Latinobarómetro); Costa Rica e Paraguai provisórios.",
             "Computed for 27 countries (World Values Survey 7, EVS 2017 and Latinobarómetro); Costa Rica and Paraguay provisional."),
    "NTAI": ("Transferência Intergeracional", "Intergenerational Transfer",
             "A escolha real que a sociedade faz entre futuro e presente: fluxo de transferências à coorte formadora frente à coorte idosa.",
             "The actual choice a society makes between future and present: flow of transfers to the formative cohort relative to the elderly cohort.",
             "Implementado por proxy: Fator_Alocativo e Farol (+/n/−), 24 países com perfil NTA.",
             "Implemented by proxy: Allocative Factor and Signal (+/n/−), 24 countries with NTA profiles."),
    "NSII": ("Sustentabilidade Institucional", "Institutional Sustainability",
             "A qualidade institucional, o ideário cultural e a capacidade de execução do Pacto: a condição de execução para políticas de longo prazo.",
             "Institutional quality, cultural ideals and the capacity to execute the Pact: the condition of execution for long-term policies.",
             "Calculado para 30 países (Worldwide Governance Indicators).",
             "Computed for 30 countries (Worldwide Governance Indicators)."),
    "NGIO": ("Glocalização", "Glocalization",
             "Retenção local de valor, autonomia alimentar e resiliência territorial, operacionalizada pelo Fator L (com o NIH como componente bioeconômico).",
             "Local value retention, food autonomy and territorial resilience, operationalised by Factor L (with the NIH as a bio-economic component).",
             "Implementado por proxy: Fator L = 1 − importações/PIB (29 países).", "Implemented by proxy: Factor L = 1 − imports/GDP (29 countries)."),
}

TXT_F = {
    "pt": {
        "titulo": "Framework Narayama: a Pentagonia de Narayama, cinco pilares da sustentabilidade intergeracional | AINU.Systems",
        "desc": "Os cinco pilares do Framework Narayama (NGII, NCII, NTAI, NSII e NGIO), o N* no centro e os instrumentos que os "
                "articulam: Farol, EIS e IES. Definições e estado de implementação no AINU.Systems.",
        "h1": "Framework Narayama: a Pentagonia de Narayama",
        "lead": "O padrão é biológico. As configurações são sociais. A sustentabilidade é civilizacional.",
        "intro": "A Pentagonia de Narayama organiza a sustentabilidade intergeracional em cinco pilares, como pétalas, com o N* no centro. "
                 "O N* é a métrica observável central; os pilares descrevem as condições que sustentam ou corroem a renovação das gerações.",
        "h_pilares": "Os cinco pilares", "sigla": "Sigla", "pilar": "Pilar", "mede": "O que mede", "estado": "Estado no AINU",
        "h_inst": "Instrumentos que articulam os pilares", "inst": "Instrumento", "func": "Função",
        "instrumentos": [
            ("N*", "N* = √(NGII_Obs × Fator_Geracional)", "Métrica observável central da renovação geracional.", "Implementado (30 países)."),
            ("Farol (Fator_Alocativo)", "C(0–25) / C(65+)", "Condicionante direto do N*: indica se a alocação favorece a coorte formadora (+) ou a idosa (−).", "Implementado por proxy (24 países)."),
            ("EIS (Equação de Isonomia Sistêmica)", "[I_HC(0–25) / C(65+)] × L × 1/(1 + λ)", "Instrumento diagnóstico operacional: identifica gargalos e orienta o IVAT.", "Calculado para 23 países; limiares ainda não calibrados (teste F8)."),
            ("IES (Índice de Equilíbrio Sistêmico)", "L × (NGII × NCII × NSII)^(1/3)", "Condição estrutural em que o N* opera; base do IVAT.", "Implementado: por país para 26 países e por setor para 24; teste F8 ainda não executado para o IES."),
        ],
        "h_urss": "URSS",
        "urss": "A Unidade de Reprodução Social Sustentável (URSS) é a estrutura funcional, de caráter privado, familiar e civil, que assume a responsabilidade efetiva pela formação de Capital Humano Relacional e pela continuidade geracional. É o objeto que os cinco pilares protegem ou expõem.",
        "h_mais": "Para saber mais",
        "mais": [("indice-narayama/", "Índice de Narayama Sistêmico (N*): metodologia e 30 países"),
                 ("papers/indice-narayama/", "Paper: Por que o Índice Narayama?"),
                 ("papers/floresta-italia/", "Paper: a floresta como lápide demográfica (Glocalização)"),
                 ("papers/emprego-nascera/", "Paper: O emprego que nascerá (URSS e retorno do investimento parental)")],
    },
    "en": {
        "titulo": "Narayama Framework: the Narayama Pentagony, five pillars of intergenerational sustainability | AINU.Systems",
        "desc": "The five pillars of the Narayama Framework (NGII, NCII, NTAI, NSII and NGIO), N* at the centre and the instruments "
                "that connect them: Signal, EIS and IES. Definitions and implementation status in AINU.Systems.",
        "h1": "Narayama Framework: the Narayama Pentagony",
        "lead": "The pattern is biological. The configurations are social. Sustainability is civilizational.",
        "intro": "The Narayama Pentagony organises intergenerational sustainability into five pillars, like petals, with N* at the centre. "
                 "N* is the central observable metric; the pillars describe the conditions that sustain or erode generational renewal.",
        "h_pilares": "The five pillars", "sigla": "Acronym", "pilar": "Pillar", "mede": "What it measures", "estado": "Status in AINU",
        "h_inst": "Instruments that connect the pillars", "inst": "Instrument", "func": "Role",
        "instrumentos": [
            ("N*", "N* = √(NGII_Obs × Generational_Factor)", "Central observable metric of generational renewal.", "Implemented (30 countries)."),
            ("Signal (Allocative Factor)", "C(0–25) / C(65+)", "Direct conditioner of N*: shows whether allocation favours the formative cohort (+) or the elderly (−).", "Implemented by proxy (24 countries)."),
            ("EIS (Systemic Isonomy Equation)", "[I_HC(0–25) / C(65+)] × L × 1/(1 + λ)", "Operational diagnostic instrument: identifies bottlenecks and guides the IVAT.", "Computed for 23 countries; thresholds not yet calibrated (test F8)."),
            ("IES (Systemic Equilibrium Index)", "L × (NGII × NCII × NSII)^(1/3)", "Structural condition in which N* operates; basis of the IVAT.", "Implemented: by country for 26 countries and by sector for 24; test F8 not yet run for the IES."),
        ],
        "h_urss": "URSS",
        "urss": "The Sustainable Social Reproduction Unit (URSS, from the Portuguese acronym) is the functional structure, private, familial and civil in nature, that takes effective responsibility for forming Relational Human Capital and for generational continuity. It is what the five pillars protect or expose.",
        "h_mais": "Further reading",
        "mais": [("indice-narayama/en/", "Narayama Systemic Index (N*): methodology and 30 countries"),
                 ("papers/indice-narayama/en/", "Paper: Why the Narayama Index?"),
                 ("papers/floresta-italia/en/", "Paper: the forest as a demographic tombstone (Glocalization)"),
                 ("papers/emprego-nascera/en/", "Paper: The job that will be born (URSS and return on parental investment)")],
    },
}


def pagina_framework(lang: str) -> str:
    T = TXT_F[lang]
    raiz = "../../" if lang == "en" else "../"
    i = 0 if lang == "pt" else 1
    pil = "".join(f"<tr><td><strong>{s}</strong></td><td>{esc(v[0 + i])}</td><td>{esc(v[2 + i])}</td><td>{esc(v[4 + i])}</td></tr>"
                  for s, v in PILARES.items())
    inst = "".join(f'<tr><td><strong>{esc(a)}</strong><br><span class="formula" style="display:inline-block;padding:.2rem .4rem;margin-top:.3rem">{esc(b)}</span></td>'
                   f"<td>{esc(c)}</td><td>{esc(d)}</td></tr>" for a, b, c, d in T["instrumentos"])
    mais = "".join(f'<li><a href="{raiz}{h}">{esc(t)}</a></li>' for h, t in T["mais"])
    corpo = f"""  <article>
    <p class="eyebrow">AINU.Systems · Framework</p>
    <h1>{T['h1']}</h1>
    <p class="lead">{T['lead']}</p>
    <p>{T['intro']}</p>

    <h2>{T['h_pilares']}</h2>
    <div class="tw"><table><thead><tr><th>{T['sigla']}</th><th>{T['pilar']}</th><th>{T['mede']}</th><th>{T['estado']}</th></tr></thead>
    <tbody>{pil}</tbody></table></div>

    <h2>{T['h_inst']}</h2>
    <div class="tw"><table><thead><tr><th>{T['inst']}</th><th>{T['func']}</th><th>{T['estado']}</th></tr></thead>
    <tbody>{inst}</tbody></table></div>

    <h2>{T['h_urss']}</h2>
    <p>{T['urss']}</p>

    <h2>{T['h_mais']}</h2>
    <ul>{mais}</ul>
  </article>"""
    ld = {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": T["h1"], "description": T["desc"],
          "url": url("framework", lang), "inLanguage": lang, "creator": {"@type": "Person", "name": AUTOR},
          "hasDefinedTerm": [{"@type": "DefinedTerm", "termCode": s, "name": v[0 + i], "description": v[2 + i]} for s, v in PILARES.items()]}
    nav = '<a href="{raiz}indice-narayama/{en}">N*</a>'
    return moldura("framework", lang, T["titulo"], T["desc"], ld, corpo, nav)


def atualiza_sitemap() -> None:
    mapa = SITE / "sitemap.xml"
    x = mapa.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in x else "\n"
    urls = "".join(f"  <url>{nl}    <loc>{url(s, l)}</loc>{nl}    <lastmod>{HOJE.isoformat()}</lastmod>{nl}"
                   f"    <changefreq>monthly</changefreq>{nl}    <priority>0.8</priority>{nl}  </url>{nl}"
                   for s in ("indice-narayama", "framework") for l in ("pt", "en"))
    bloco = f"  <!-- CONCEITOS-BEGIN -->{nl}{urls}  <!-- CONCEITOS-END -->{nl}"
    if "<!-- CONCEITOS-BEGIN -->" in x:
        x = re.sub(r"  <!-- CONCEITOS-BEGIN -->.*?<!-- CONCEITOS-END -->\r?\n", lambda _m: bloco, x, flags=re.S)
    else:
        x = x.replace("</urlset>", bloco + "</urlset>")
    mapa.write_bytes(x.encode("utf-8"))


def main() -> None:
    """Grava a fonte da página do Framework. Desde 20/12/2026 a página do N* e o bloco CONCEITOS do sitemap são montados por
    scripts/site_ainu/montar_site.py (rode-o depois deste)."""
    for lang in ("pt", "en"):
        destino = RAIZ / "site_ainu" / f"framework_{lang}.html"
        destino.write_bytes(pagina_framework(lang).encode("utf-8"))
        print("ok:", destino.relative_to(RAIZ))


if __name__ == "__main__":
    main()
