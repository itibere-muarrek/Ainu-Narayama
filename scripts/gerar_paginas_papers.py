"""
Gera uma página HTML por paper e por idioma em landing/ainu-systems/papers/, para busca (Google e Google Scholar).

Por quê: o Search Console mostra que os PDFs em inglês recebem a maior parte das impressões do ainu.systems, mas PDF solto
posiciona mal e não leva o visitante ao resto do site. Cada página traz título, autor, data, resumo, palavras-chave, links
para os PDFs e para Academia.edu / ResearchGate / DOI, e as meta tags "citation_*" que o Google Scholar usa para indexar.

Saídas:
  landing/ainu-systems/papers/<slug>/index.html      (português)
  landing/ainu-systems/papers/<slug>/en/index.html   (inglês)
  landing/ainu-systems/sitemap.xml                   (bloco entre <!-- PAPERS-BEGIN --> e <!-- PAPERS-END -->)

Entradas: os PDFs em landing/ainu-systems/papers/ (o resumo e as palavras-chave são lidos do PDF, então basta rodar de novo
quando um PDF for atualizado) e os metadados do dicionário PAPERS abaixo (títulos, datas, links).
Depende de pymupdf (pip install pymupdf), só para rodar localmente; o site publicado é HTML estático.

Rodar da raiz do repositório:  python scripts/gerar_paginas_papers.py
"""

from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

import pymupdf

RAIZ = Path(__file__).resolve().parent.parent
SITE = RAIZ / "landing" / "ainu-systems"
PASTA = SITE / "papers"
BASE = "https://ainu.systems"
HOJE = date(2026, 12, 13)

AUTOR = "Itiberê L. G. C. Muarrek"
AUTOR_CITACAO = "Muarrek, Itiberê L. G. C."
INSTITUICAO = "AINU.Systems Research — Narayama Systemic Project"

# Ordem = ordem de exibição (mais recente primeiro). "pdfs": (rótulo PT, rótulo EN, arquivo sem o sufixo -pt/-en.pdf).
# O primeiro PDF da lista é o texto principal: é dele que saem o resumo e as palavras-chave, e é ele que vai em citation_pdf_url.
PAPERS = [
    {
        "slug": "emprego-nascera",
        "tag": "Paper 3",
        "data": "2026/11/17",
        "data_txt": {"pt": "17 de novembro de 2026 · versão 2.7", "en": "November 17, 2026 · version 2.7"},
        "titulo": {
            "pt": "O emprego que nascerá: ciclo geracional, URSS e retorno do investimento parental em Costa Rica, Coreia do Sul e Itália",
            "en": "The job that will be born: generational cycle, URSS, and return on parental investment in Costa Rica, South Korea, and Italy",
        },
        "titulo_curto": {"pt": "O emprego que nascerá", "en": "The job that will be born"},
        "pdfs": [
            ("Texto integral", "Full text", "paper-emprego-nascera-integral"),
            ("Versão resumida", "Abridged version", "paper-emprego-nascera-resumido"),
            ("Artigo de divulgação", "Non-technical article", "paper-emprego-nascera-artigo"),
        ],
        "doi": {"pt": "10.5281/zenodo.24326808", "en": "10.5281/zenodo.24326808"},
        "doi_nota": {"pt": "DOI do texto integral (versão em inglês, Zenodo)", "en": "DOI of the full text (English version, Zenodo)"},
        "academia": {
            "pt": "https://www.academia.edu/180953467/O_emprego_que_nascer%C3%A1_ciclo_geracional_URSS_e_retorno_do_investimento_parental_em_Costa_Rica_Coreia_do_Sul_e_It%C3%A1lia",
            "en": "https://www.academia.edu/180953030/The_job_that_will_be_born_generational_cycle_URSS_and_return_on_parental_investment_in_Costa_Rica_South_Korea_and_Italy",
        },
        "researchgate": None,
        "extra": {
            "pt": '<a href="../../metodo-paper3/">Método: como o estudo raciocina e como calcula</a> · <a href="../../metodo-paper3/calculos/">As tabelas de resultados</a>',
            "en": '<a href="../../../metodo-paper3/?lang=en">Method: how the study reasons and calculates</a> · <a href="../../../metodo-paper3/calculos/?lang=en">The results tables</a>',
        },
        "nota": None,
    },
    {
        "slug": "indice-narayama",
        "tag": "Paper 2",
        "data": "2026/10",
        "data_txt": {"pt": "outubro de 2026", "en": "October 2026"},
        "titulo": {
            "pt": "Por que o Índice Narayama? Extensão da vida e redução do potencial geracional: custos da reprodução social e a necessidade de uma nova métrica demográfica",
            "en": "Why the Narayama Index? Life extension and the reduction of generational potential: costs of social reproduction and the need for a new demographic metric",
        },
        "titulo_curto": {"pt": "Por que o Índice Narayama?", "en": "Why the Narayama Index?"},
        "pdfs": [("Texto completo", "Full text", "paper-indice-narayama")],
        "doi": {"pt": "10.13140/RG.2.2.16911.55206", "en": None},
        "doi_nota": {"pt": "DOI (ResearchGate)", "en": "DOI of the original Portuguese version (ResearchGate)"},
        "doi_en_mostra": "10.13140/RG.2.2.16911.55206",
        "academia": {
            "pt": "https://www.academia.edu/178217203/POR_QUE_%C3%8DNDICE_NARAYAMA_Extens%C3%A3o_da_vida_e_redu%C3%A7%C3%A3o_do_potencial_geracional_custos_da_reprodu%C3%A7%C3%A3o_social_e_a_necessidade_de_uma_nova_m%C3%A9trica_demogr%C3%A1fica",
            "en": "https://www.academia.edu/178217509/WHY_THE_NARAYAMA_INDEX_Life_Extension_and_the_Reduction_of_Generational_Potential_Costs_of_Social_Reproduction_and_the_Need_for_a_New_Demographic_Metric",
        },
        "researchgate": {
            "pt": "https://www.researchgate.net/publication/415288735_POR_QUE_O_INDICE_NARAYAMA",
            "en": "https://www.researchgate.net/publication/415288500_WHY_THE_NARAYAMA_INDEX",
        },
        "extra": None,
        "nota": None,
    },
    {
        "slug": "floresta-italia",
        "tag": "Paper 1",
        "data": "2026/08",
        "data_txt": {"pt": "agosto de 2026", "en": "August 2026"},
        "titulo": {
            "pt": "Glocalização destruída, reprodução geracional colapsada: a floresta como lápide demográfica nas cidades pequenas e médias da Itália",
            "en": "Glocalization destroyed, generational reproduction collapsed: the forest as a demographic tombstone in small and medium Italian cities",
        },
        "titulo_curto": {"pt": "A floresta como lápide demográfica", "en": "The forest as a demographic tombstone"},
        "pdfs": [("Texto completo", "Full text", "paper-floresta-italia")],
        "doi": {"pt": "10.13140/RG.2.2.29067.25122", "en": None},
        "doi_nota": {"pt": "DOI (ResearchGate)", "en": "DOI of the original Portuguese version (ResearchGate)"},
        "doi_en_mostra": "10.13140/RG.2.2.29067.25122",
        "academia": {
            "pt": "https://www.academia.edu/172714304/Glocaliza%C3%A7%C3%A3o_Destru%C3%ADda_Reprodu%C3%A7%C3%A3o_Geracional_Colapsada_A_Floresta_como_L%C3%A1pide_Demogr%C3%A1fica_nas_Cidades_Pequenas_e_M%C3%A9dias_da_It%C3%A1lia",
            "en": "https://www.academia.edu/172714222/Glocalization_Collapse_and_Generational_Reproduction_Failure_in_Small_and_Medium_Italian_Cities_The_Narayama_Systemic_and_the_Forest_as_Demographic_Tombstone",
        },
        "researchgate": None,
        "extra": None,
        "nota": {
            "pt": "O PDF está em revisão: a versão 2 trará os valores atuais do AINU. Os números do resumo abaixo são os da versão 1.",
            "en": "The PDF is under revision: version 2 will bring AINU's current values. The figures in the abstract below are those of version 1.",
        },
    },
]

TXT = {
    "pt": {
        "voltar": "Publicações", "resumo": "Resumo", "kw": "Palavras-chave", "baixar": "Baixar (PDF)",
        "tambem": "Também disponível em", "citar": "Como citar", "outro": "Read in English",
        "aviso": "Working paper. Estudo exploratório, com resultados preliminares.",
        "rodape": "AINU.Systems Research (pesquisa independente)", "wp": "Working paper",
        "outros": "Outras publicações",
    },
    "en": {
        "voltar": "Publications", "resumo": "Abstract", "kw": "Keywords", "baixar": "Download (PDF)",
        "tambem": "Also available on", "citar": "How to cite", "outro": "Ler em português",
        "aviso": "Working paper. Exploratory study with preliminary results.",
        "rodape": "AINU.Systems Research (independent research)", "wp": "Working paper",
        "outros": "Other publications",
    },
}

CSS = """
    :root { --ink:#0D1B2A; --ink-soft:#3D5166; --sky:#1B6CA8; --glow:#6E92A8; --paper:#F7F9FB; --divider:#D8E4EE; --white:#FFFFFF;
            --f-body:'Inter', system-ui, sans-serif; --f-mono:'JetBrains Mono','Courier New',monospace; }
    * { box-sizing: border-box; }
    body { margin:0; font-family:var(--f-body); color:var(--ink); background:var(--paper); line-height:1.65; }
    nav { position:sticky; top:0; z-index:5; background:var(--white); border-bottom:1px solid var(--divider); display:flex; align-items:center; justify-content:space-between; padding:.7rem 1.2rem; }
    .nav-logo { font-family:var(--f-mono); letter-spacing:.14em; font-size:.8rem; color:var(--sky); text-decoration:none; }
    .nav-right a { font-size:.85rem; color:var(--ink-soft); text-decoration:none; margin-left:1rem; }
    .nav-right a:hover { color:var(--sky); }
    main { max-width:820px; margin:0 auto; padding:2rem 1.2rem 3rem; }
    .eyebrow { font-family:var(--f-mono); font-size:.72rem; letter-spacing:.14em; text-transform:uppercase; color:var(--glow); margin:0; }
    h1 { font-size:clamp(1.5rem,4vw,2.1rem); line-height:1.25; margin:.4rem 0 .8rem; }
    h2 { font-size:1.15rem; margin:2rem 0 .4rem; padding-top:1rem; border-top:1px solid var(--divider); }
    p, li { color:var(--ink-soft); }
    .meta { font-size:.92rem; color:var(--ink); margin:.2rem 0; }
    .aviso { background:#EAF2F9; border-left:4px solid var(--sky); padding:.7rem 1rem; border-radius:6px; margin:1.2rem 0; color:var(--ink); font-size:.92rem; }
    .resumo { color:var(--ink); text-align:justify; hyphens:auto; }
    .kw { font-size:.9rem; }
    a { color:var(--sky); }
    .down { display:inline-block; margin:.2rem .5rem .5rem 0; padding:.45rem .9rem; border:1px solid var(--sky); border-radius:6px; text-decoration:none; font-size:.88rem; }
    .cita { font-family:var(--f-mono); font-size:.8rem; background:var(--white); border:1px solid var(--divider); border-radius:6px; padding:.7rem .9rem; color:var(--ink); }
    footer { max-width:820px; margin:0 auto; padding:0 1.2rem 3rem; font-size:.85rem; color:var(--ink-soft); }
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def ler_resumo(pdf: Path, lang: str) -> tuple[str, str]:
    """Resumo e palavras-chave das 3 primeiras páginas do PDF."""
    doc = pymupdf.open(pdf)
    t = "\n".join(doc[i].get_text() for i in range(min(3, len(doc))))
    t = re.sub(r"-\n(?=\S)", "-", t)  # hífen no fim da linha: "TFT(t-\n25)" -> "TFT(t-25)", "Jiménez-\nFontana"
    t = re.sub(r"\s+", " ", t)
    # cabeçalho/rodapé de página que cai no meio do resumo quando ele passa de uma página
    t = re.sub(r" ?AINU\.Systems Research - Narayama Systemic Project Itiberê L\. G\. C\. Muarrek \| (?:Página|Page) \d+", "", t)
    rotulo = "ABSTRACT" if lang == "en" else "RESUMO"
    i = t.find(rotulo)
    if i < 0:
        raise SystemExit(f"{pdf.name}: não achei '{rotulo}'")
    s = t[i + len(rotulo):].strip()
    fins = [s.find(k) for k in ("Keywords", "Key words", "Palavras-chave", "ABSTRACT", "1. INTRODU", "1 INTRODU")]
    j = min([x for x in fins if x > 0] or [len(s)])
    m = re.search(r"(?:Keywords|Key words|Palavras-chave)\s*:?\s*(.+?\.)(?:\s|$)", s)
    resumo = re.sub(r"^\d+\s+", "", s[:j].strip())
    resumo = re.sub(r"\s+\d+$", "", resumo)  # número de página solto no fim
    return resumo, (m.group(1).strip().rstrip(".") if m else "")


def url(p: dict, lang: str) -> str:
    return f"{BASE}/papers/{p['slug']}/" + ("en/" if lang == "en" else "")


def pagina(p: dict, lang: str) -> str:
    T = TXT[lang]
    outro = "pt" if lang == "en" else "en"
    raiz = "../../../" if lang == "en" else "../../"  # da página até landing/ainu-systems/
    principal = f"{p['pdfs'][0][2]}-{lang}.pdf"
    resumo, kw = ler_resumo(PASTA / principal, lang)
    titulo = p["titulo"][lang]
    descricao = resumo if len(resumo) <= 300 else resumo[:297].rsplit(" ", 1)[0] + "…"
    doi = p["doi"][lang]
    doi_mostra = doi or p.get("doi_en_mostra")

    meta_cit = [
        ("citation_title", titulo),
        ("citation_author", AUTOR_CITACAO),
        ("citation_publication_date", p["data"]),
        ("citation_technical_report_institution", INSTITUICAO),
        ("citation_technical_report_number", f"Working Paper — {p['tag']}"),
        ("citation_language", lang),
        ("citation_pdf_url", f"{BASE}/papers/{principal}"),
        ("citation_abstract_html_url", url(p, lang)),
    ]
    if doi:
        meta_cit.append(("citation_doi", doi))
    for k in [x.strip() for x in re.split(r"[;,]", kw) if x.strip()]:
        meta_cit.append(("citation_keywords", k))
    metas = "\n".join(f'  <meta name="{n}" content="{esc(v)}">' for n, v in meta_cit)

    ld = {
        "@context": "https://schema.org",
        "@type": "ScholarlyArticle",
        "headline": titulo[:110],
        "name": titulo,
        "author": {"@type": "Person", "name": AUTOR},
        "datePublished": p["data"].replace("/", "-"),
        "inLanguage": lang,
        "abstract": resumo,
        "keywords": kw,
        "url": url(p, lang),
        "publisher": {"@type": "Organization", "name": "AINU.Systems Research", "url": f"{BASE}/"},
        "encoding": {"@type": "MediaObject", "contentUrl": f"{BASE}/papers/{principal}", "encodingFormat": "application/pdf"},
        "sameAs": [x for x in [f"https://doi.org/{doi}" if doi else None, p["academia"][lang],
                               (p["researchgate"] or {}).get(lang)] if x],
    }
    ld_txt = json.dumps(ld, ensure_ascii=False, indent=2).replace("</", "<\\/")

    botoes = "\n".join(
        f'    <p class="meta"><strong>{esc(pt if lang == "pt" else en)}:</strong> '
        f'<a class="down" href="{raiz}papers/{arq}-{lang}.pdf">{T["baixar"]}</a></p>'
        for pt, en, arq in p["pdfs"]
    )
    fora = [f'<a href="{esc(p["academia"][lang])}" target="_blank" rel="noopener">Academia.edu</a>']
    if p["researchgate"]:
        fora.append(f'<a href="{esc(p["researchgate"][lang])}" target="_blank" rel="noopener">ResearchGate</a>')
    doi_html = (f'<p class="meta">{esc(p["doi_nota"][lang])}: <a href="https://doi.org/{doi_mostra}" target="_blank" rel="noopener">{doi_mostra}</a></p>'
                if doi_mostra else "")
    nota = f'<div class="aviso">{esc(p["nota"][lang])}</div>' if p["nota"] else ""
    extra = f'<p class="meta">{p["extra"][lang]}</p>' if p["extra"] else ""
    cita = (f"{AUTOR_CITACAO} ({p['data'][:4]}). {titulo}. {T['wp']}, AINU.Systems Research."
            + (f" https://doi.org/{doi_mostra}" if doi_mostra else f" {url(p, lang)}"))
    outros = " · ".join(
        f'<a href="{raiz}papers/{q["slug"]}/{"en/" if lang == "en" else ""}">{esc(q["titulo_curto"][lang])}</a>'
        for q in PAPERS if q is not p
    )
    link_outro = f"{raiz}papers/{p['slug']}/" + ("en/" if outro == "en" else "")
    home = raiz + ("?lang=en" if lang == "en" else "") + "#publicacoes"

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(titulo)} | AINU.Systems</title>
  <meta name="description" content="{esc(descricao)}">
  <meta name="robots" content="index, follow">
  <link rel="icon" type="image/png" href="{raiz}Ainu.png">
  <link rel="canonical" href="{url(p, lang)}">
  <link rel="alternate" hreflang="pt" href="{url(p, 'pt')}">
  <link rel="alternate" hreflang="en" href="{url(p, 'en')}">
  <link rel="alternate" hreflang="x-default" href="{url(p, 'en')}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{url(p, lang)}">
  <meta property="og:title" content="{esc(titulo)}">
  <meta property="og:description" content="{esc(descricao)}">
  <meta property="og:image" content="{BASE}/og-image.jpg">
{metas}
  <script type="application/ld+json">
{ld_txt}
  </script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');{CSS}  </style>
</head>
<body>
<nav>
  <a class="nav-logo" href="{raiz}{'?lang=en' if lang == 'en' else ''}">AINU.SYSTEMS</a>
  <div class="nav-right">
    <a href="{home}">{T['voltar']}</a>
    <a href="{link_outro}" hreflang="{outro}" lang="{outro}">{T['outro']}</a>
  </div>
</nav>
<main>
  <article>
    <p class="eyebrow">AINU.Systems Research · {p['tag']}</p>
    <h1>{esc(titulo)}</h1>
    <p class="meta">{AUTOR} · {T['wp']} · {p['data_txt'][lang]}</p>
    <div class="aviso">{T['aviso']}</div>
    {nota}
{botoes}
    {extra}

    <h2>{T['resumo']}</h2>
    <p class="resumo">{esc(resumo)}</p>
    {f'<p class="kw"><strong>{T["kw"]}:</strong> {esc(kw)}.</p>' if kw else ''}

    <h2>{T['citar']}</h2>
    <p class="cita">{esc(cita)}</p>
    {doi_html}
    <p class="meta">{T['tambem']}: {' · '.join(fora)}</p>

    <h2>{T['outros']}</h2>
    <p class="meta">{outros}</p>
  </article>
</main>
<footer>
  <p>{AUTOR} · {T['rodape']} · <a href="{raiz}{'?lang=en' if lang == 'en' else ''}">ainu.systems</a></p>
</footer>
</body>
</html>
"""


def atualiza_sitemap() -> None:
    mapa = SITE / "sitemap.xml"
    x = mapa.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in x else "\n"
    urls = "".join(
        f"  <url>{nl}    <loc>{url(p, lang)}</loc>{nl}    <lastmod>{HOJE.isoformat()}</lastmod>{nl}"
        f"    <changefreq>monthly</changefreq>{nl}    <priority>0.7</priority>{nl}  </url>{nl}"
        for p in PAPERS for lang in ("pt", "en")
    )
    bloco = f"  <!-- PAPERS-BEGIN -->{nl}{urls}  <!-- PAPERS-END -->{nl}"
    if "<!-- PAPERS-BEGIN -->" in x:
        x = re.sub(r"  <!-- PAPERS-BEGIN -->.*?<!-- PAPERS-END -->\r?\n", lambda _m: bloco, x, flags=re.S)
    else:
        x = x.replace("</urlset>", bloco + "</urlset>")
    mapa.write_bytes(x.encode("utf-8"))


def main() -> None:
    for p in PAPERS:
        for lang in ("pt", "en"):
            destino = PASTA / p["slug"] / ("en" if lang == "en" else "") / "index.html"
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(pagina(p, lang).encode("utf-8"))
            print("ok:", destino.relative_to(RAIZ))
    atualiza_sitemap()
    print("ok: sitemap.xml")


if __name__ == "__main__":
    main()
