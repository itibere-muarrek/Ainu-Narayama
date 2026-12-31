"""
narayama.live/tabela-geracional/: a página do aplicativo público (app/narayama_live/app.py) como página estática, sem servidor.

Mesmo conteúdo do aplicativo, nos 9 idiomas, com os textos de src/i18n.py: régua das 5 zonas, "Como ler o N*", Tabela Geracional
dos 12 países (N* e farol, população atual e, ao passar o mouse, em 2074: tendência mantida → volta a 2,1), tabela e gráfico do N*, glossário resumido.
N*, zona, farol e população vêm do registro único; 2074, de home/dados.json (regra do autor, 29/12/2026).
Cada cartão leva à página do país. Idempotente.
Uso: python scripts/narayama_live/gerar_tabela_geracional.py
"""

import html
import re
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(Path(__file__).parent))
from gerar_paises import BASE_URL, COR, IDIOMAS, T, dicionario_home, moldura, slug  # noqa: E402
from src.config import (LIMIARES_5_ZONAS_NORMALIZADOS as LIM, PAISES_ADICIONAIS_NARAYAMA_LIVE,  # noqa: E402
                        PAISES_DESTAQUE_NARAYAMA_LIVE, PAISES_EXEMPLO_ZONAS_NARAYAMA_LIVE)
from src.i18n import nome_pais, nome_zona, sem_dado, sufixo_milhoes, t  # noqa: E402
from src.i18n_reino_unido import marcado  # noqa: E402
from src.registro_n import carregar  # noqa: E402
import tendencia_mantida as tm  # noqa: E402

_t = t
t = lambda chave, lang: _t(chave, lang).replace("\\*", "*") if "\\*" in _t(chave, lang) and chave not in MD_KEYS else _t(chave, lang)
MD_KEYS = {"narayama_intro", "tabela_geracional_caption_mapa", "tabela_geracional_intro", "n_star_explicacao_curta", "narayama_info", "ler_renovacao_insuficiente", "n_obs_nota_publica", "narayama_caption_grade",
           "farol_provisorio_caption", "projecoes_resumo_curto", "estoque_nao_e_fluxo", "caption_arrow_narayama", "glossario_intro", "indice_narayama_seta"}

PAGINA = RAIZ / "landing" / "narayama-live" / "tabela-geracional" / "index.html"
CODIGOS = PAISES_DESTAQUE_NARAYAMA_LIVE + PAISES_EXEMPLO_ZONAS_NARAYAMA_LIVE + PAISES_ADICIONAIS_NARAYAMA_LIVE
VIRGULA = {"pt", "es", "fr", "it", "fi"}

# Mapa-múndi (layout de 27/12/2026, a partir do protótipo do autor): posição aproximada (linha, coluna) de cada país/território
# no globo; os 33 países do AINU (registro único do N*) aparecem coloridos pela zona, com N*, farol e população; os demais
# países/territórios do mundo, só a sigla, sem dado. Substitui a grade() em 5 colunas por zona (até 27/12/2026, ver git).
WORLD_TILES = [
    ("GRL", 1, 5), ("CAN", 2, 2), ("USA", 3, 2), ("MEX", 4, 2),
    ("GTM", 5, 2), ("BLZ", 5, 3), ("HND", 6, 3), ("SLV", 6, 2), ("NIC", 7, 3), ("CRI", 8, 3), ("PAN", 8, 4),
    ("CUB", 5, 4), ("JAM", 6, 4), ("HTI", 5, 5), ("DOM", 5, 6), ("PRI", 5, 7),
    ("COL", 9, 4), ("VEN", 8, 5), ("GUY", 8, 6), ("SUR", 8, 7), ("GUF", 8, 8), ("ECU", 9, 3), ("PER", 10, 4), ("BOL", 10, 5),
    ("BRA", 9, 6), ("PRY", 10, 6), ("URY", 11, 6), ("CHL", 11, 4), ("ARG", 11, 5),
    ("ISL", 1, 9), ("IRL", 3, 9), ("NIR", 2, 9), ("SCT", 2, 10), ("WLS", 4, 9), ("ENG", 3, 10), ("PRT", 5, 9), ("ESP", 5, 10), ("FRA", 4, 10), ("BEL", 3, 11), ("NLD", 2, 11),
    ("DEU", 3, 12), ("DNK", 2, 12), ("NOR", 1, 11), ("SWE", 1, 12), ("FIN", 1, 13), ("CHE", 4, 11), ("ITA", 5, 11), ("AUT", 4, 12),
    ("CZE", 3, 13), ("POL", 2, 13), ("SVK", 3, 14), ("HUN", 4, 13), ("SVN", 4, 14), ("HRV", 5, 12), ("BIH", 5, 13), ("SRB", 5, 14),
    ("MNE", 6, 11), ("XKX", 6, 12), ("ALB", 6, 13), ("MKD", 6, 14), ("GRC", 6, 15), ("ROU", 4, 15), ("BGR", 5, 15), ("MDA", 4, 16),
    ("UKR", 3, 15), ("BLR", 2, 15), ("EST", 1, 14), ("LVA", 2, 14), ("LTU", 3, 16), ("CYP", 6, 19),
    ("MAR", 7, 10), ("DZA", 7, 11), ("TUN", 7, 12), ("LBY", 7, 13), ("EGY", 7, 14),
    ("ESH", 7, 9), ("SEN", 8, 9), ("MRT", 8, 10), ("MLI", 8, 11), ("NER", 8, 12), ("TCD", 8, 13), ("SDN", 8, 14), ("ERI", 8, 15), ("DJI", 8, 16),
    ("GMB", 9, 8), ("GNB", 10, 8), ("GIN", 9, 9), ("SLE", 10, 9), ("LBR", 10, 10), ("CIV", 9, 10), ("BFA", 9, 11), ("GHA", 9, 12),
    ("TGO", 11, 10), ("BEN", 11, 11), ("NGA", 9, 13), ("CAF", 9, 14), ("SSD", 9, 15), ("ETH", 9, 16), ("SOM", 9, 17),
    ("GNQ", 10, 17), ("GAB", 10, 11), ("CMR", 10, 12), ("COG", 10, 13), ("COD", 10, 14), ("UGA", 10, 15), ("KEN", 10, 16),
    ("RWA", 11, 18), ("BDI", 12, 18),
    ("AGO", 11, 12), ("ZMB", 11, 13), ("MWI", 11, 14), ("TZA", 11, 15), ("MOZ", 11, 16), ("MDG", 11, 17),
    ("NAM", 12, 12), ("BWA", 12, 13), ("ZWE", 12, 14), ("ZAF", 12, 15), ("LSO", 12, 16), ("SWZ", 12, 17),
    ("RUS", 1, 17), ("GEO", 3, 17), ("ARM", 4, 17), ("AZE", 5, 17),
    ("KAZ", 2, 17), ("KGZ", 2, 18), ("TJK", 3, 19), ("UZB", 3, 18), ("TKM", 4, 18), ("MNG", 2, 20),
    ("TUR", 6, 16), ("SYR", 6, 17), ("LBN", 7, 15), ("IRQ", 6, 18), ("IRN", 5, 18), ("ISR", 7, 16), ("PSE", 8, 17), ("JOR", 7, 17),
    ("SAU", 7, 18), ("KWT", 7, 19), ("ARE", 8, 20), ("YEM", 8, 18), ("OMN", 8, 19),
    ("AFG", 5, 19), ("PAK", 6, 20), ("IND", 7, 20), ("NPL", 6, 21), ("BTN", 5, 21), ("BGD", 7, 21), ("LKA", 8, 21),
    ("CHN", 4, 21), ("PRK", 3, 22), ("KOR", 4, 22), ("JPN", 3, 24), ("TWN", 5, 22),
    ("MMR", 6, 22), ("THA", 7, 22), ("LAO", 6, 23), ("VNM", 7, 23), ("KHM", 8, 22), ("MYS", 8, 23), ("PHL", 6, 24), ("IDN", 9, 23), ("TLS", 9, 24),
    ("PNG", 9, 25), ("AUS", 11, 24), ("NZL", 12, 26),
]
SERIES_1 = ["VAT", "MCO", "SMR", "LIE", "AND", "LUX", "MLT", "GIB", "SGP", "BHR", "QAT", "HKG", "MAC", "BRN"]
SERIES_2 = ["ATG", "BRB", "BHS", "DMA", "GRD", "KNA", "LCA", "VCT", "TTO", "CPV", "STP", "COM", "SYC", "MUS", "MDV", "FJI",
            "WSM", "TON", "TUV", "PLW", "MHL", "FSM", "KIR", "NRU", "VUT", "SLB"]
SEM_DADO_TILE = {"pt": "sem dado ainda", "en": "no data yet", "es": "sin dato todavía", "fr": "pas encore de données",
                  "it": "nessun dato ancora", "zh": "暂无数据", "ja": "データなし", "ko": "데이터 없음", "fi": "ei vielä tietoa"}


def n(v: float, casas: int, lang: str) -> str:
    s = f"{v:,.{casas}f}" if casas else f"{v:.0f}"  # inteiros sem separador de milhar, como no aplicativo
    return s.translate(str.maketrans(",.", ".,")) if lang in VIRGULA else s


def md(s: str) -> str:
    """Markdown simples dos textos do aplicativo -> HTML (parágrafos, listas, ###, negrito, itálico, links)."""
    s = s.replace("\\*", "\x01")
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s); s = re.sub(r"(?<!\w)\*(\S.*?)\*(?!\w)", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    out = []
    for bloco in re.split(r"\n\s*\n", s.strip()):
        linhas = [l for l in bloco.split("\n") if l.strip()]
        if linhas and all(re.match(r"\s*[-•] ", l) for l in linhas):
            out.append("<ul>" + "".join(f"<li>{re.sub(r'^\s*[-•] ', '', l)}</li>" for l in linhas) + "</ul>")
        elif linhas and linhas[0].startswith("#"):
            out.append(f"<h3>{linhas[0].lstrip('#').strip()}</h3>" + ("<p>" + "<br>".join(linhas[1:]) + "</p>" if linhas[1:] else ""))
        else:
            out.append("<p>" + "<br>".join(linhas) + "</p>")
    return "".join(out).replace("\x01", "*")


def regua(lang: str) -> str:
    fx = [(None, LIM["pec"]), (LIM["pec"], LIM["tensao_acelerada"]), (LIM["tensao_acelerada"], LIM["pea"]), (LIM["pea"], LIM["tensao_populacional"]), (LIM["tensao_populacional"], None)]
    nomes = ["Colapso de Narayama (PEC)", "Tensão Acelerada", "Ponto de Equilíbrio Autossustentável (PEA)", "Tensão Populacional", "Saturação por Excesso de Contingente (PEEC)"]
    seg = []
    for z, sig, (lo, hi) in zip(nomes, ["PEC", "TA", "PEA", "TP", "PEEC"], fx):
        faixa = f"< {n(hi, 2, lang)}" if lo is None else f"≥ {n(lo, 2, lang)}" if hi is None else f"{n(lo, 2, lang)}–{n(hi, 2, lang)}"
        seg.append(f'<div class="rg" style="background:{COR[sig]}"><b>{html.escape(nome_zona(z, lang))}</b><span>{faixa}</span></div>')
    return '<div class="regua">' + "".join(seg) + "</div>"


def _farol(r) -> str | None:
    """r.farol vem do DataFrame; quando ausente, o pandas devolve NaN (float), não None."""
    return r.farol if isinstance(r.farol, str) else None


def mapa_mundo(todos: pd.DataFrame, lang: str) -> str:
    """todos: os 33 países do AINU (registro único), não só os 12 do destaque do narayama.live."""
    sd, mi = sem_dado(lang), sufixo_milhoes(lang)
    ativos = {r.iso: r for r in todos.itertuples()}; casa = tm.dados()
    p74 = lambda i: (f'2074: {t("tendencia_label_curto", lang)} {n(casa[i]["pop"][2074 - 1950], 0, lang)}{mi} → {t("cenario_label_curto", lang)} {n(casa[i]["popmeta"][2074 - 2024], 0, lang)}{mi}')
    tag_sd = SEM_DADO_TILE.get(lang, SEM_DADO_TILE["en"])
    celulas = []
    for iso, row, col in WORLD_TILES:
        if iso in ativos:
            r = ativos[iso]
            celulas.append(f'<a class="wgc" style="grid-row:{row};grid-column:{col};background:{COR[r.zona_sigla]}" '
                           f'href="/pais/{slug(r.nome)}/" title="{html.escape(marcado(r.iso, lang))} · {html.escape(p74(iso))}">'
                           f'<span class="wn">{iso}</span>'
                           f'<span class="wv">{n(r.n_estrela, 2, lang)}<small> ({_farol(r) or sd})</small></span>'
                           f'<span class="wp">{n(r.populacao_milhoes, 0, lang)}{mi}</span></a>')
        else:
            celulas.append(f'<div class="wgt" style="grid-row:{row};grid-column:{col}" title="{iso} — {html.escape(tag_sd)}">{iso}</div>')
    serie = lambda isos: "".join(f'<div class="wgt" title="{i} — {html.escape(tag_sd)}">{i}</div>' for i in isos)
    nomes_zona = ["Colapso de Narayama (PEC)", "Tensão Acelerada", "Ponto de Equilíbrio Autossustentável (PEA)", "Tensão Populacional", "Saturação por Excesso de Contingente (PEEC)"]
    legenda = "".join(f'<span class="wleg" style="background:{COR[s]}">{html.escape(nome_zona(z, lang))}</span>' for z, s in zip(nomes_zona, ["PEC", "TA", "PEA", "TP", "PEEC"]))
    return (f'<div class="wleg-row">{legenda}<span class="wleg wleg-nd">{html.escape(tag_sd)}</span></div>'
            f'<div class="worldwrap"><div class="worldgrid">{"".join(celulas)}</div>'
            f'<div class="seriesgrid">{serie(SERIES_1)}</div><div class="seriesgrid">{serie(SERIES_2)}</div></div>')


def tabela(df: pd.DataFrame, lang: str) -> str:
    tag = t("exemplo_pedagogico_tag", lang); lin = []
    for r in df.sort_values("n_estrela").itertuples():
        nome = nome_pais(r.iso, lang) + (f" ({tag})" if r.iso in PAISES_EXEMPLO_ZONAS_NARAYAMA_LIVE else "")
        lin.append(f'<tr><td><a href="/pais/{slug(r.nome)}/">{html.escape(nome)}</a></td><td class="r">{n(r.n_estrela, 2, lang)}{f"({_farol(r)})" if _farol(r) else ""}</td>'
                   f'<td>{html.escape(nome_zona(r.zona, lang))}</td></tr>')
    return (f'<table><thead><tr><th>{html.escape(t("col_pais", lang))}</th><th class="r">N*</th><th>{html.escape(t("col_status", lang))}</th></tr></thead>'
            f'<tbody>{"".join(lin)}</tbody></table>')


def barras(df: pd.DataFrame, lang: str) -> str:
    d = df.sort_values("n_estrela"); W, L, R, h = 640, 150, 50, 24; H = len(d) * h + 10; mx = max(2.2, float(d.n_estrela.max()) * 1.05)
    x = lambda v: L + v / mx * (W - L - R); g = []
    for z, (a, b) in {"PEC": (0, .7071), "TA": (.7071, .9), "PEA": (.9, 1.4), "TP": (1.4, 2.0), "PEEC": (2.0, mx)}.items():
        g.append(f'<rect x="{x(a):.1f}" y="0" width="{x(min(b, mx)) - x(a):.1f}" height="{H}" fill="{COR[z]}" opacity=".35"/>')
    for i, r in enumerate(d.itertuples()):
        y = 5 + i * h; fr = _farol(r)
        g.append(f'<text x="{L - 8}" y="{y + 15}" class="ax" text-anchor="end">{html.escape(nome_pais(r.iso, lang))}</text>'
                 f'<rect x="{L}" y="{y + 4}" width="{x(r.n_estrela) - L:.1f}" height="{h - 9}" rx="3" fill="{"#1B6CA8" if fr == "+" else "#5d7a94" if fr else "#9aa9b6"}"/>'
                 f'<text x="{x(r.n_estrela) + 5:.1f}" y="{y + 15}" class="lb">{n(r.n_estrela, 2, lang)}{f" ({fr})" if fr else ""}</text>')
    tit = t("bar_chart_title", lang).replace("\\*", "*")
    return f'<p class="small"><b>{html.escape(tit)}</b></p><svg viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(tit)}">{"".join(g)}</svg>'


CSS_EXTRA = """
.regua{display:flex;border:2px solid #1a1a1a;border-radius:6px;overflow:hidden;margin:.8rem 0}.rg{flex:1;padding:.5rem .3rem;text-align:center;font-family:var(--f-mono);font-size:.68rem;border-right:1px solid #1a1a1a}
.rg:last-child{border-right:0}.rg b{display:block;font-size:.7rem}.grade{display:flex;gap:8px;align-items:flex-start;border-bottom:2px solid #1a1a1a;padding-bottom:8px;overflow-x:auto}
.gcol{flex:1;min-width:130px}.gh{font-size:.75rem;font-weight:600;text-align:center;margin-bottom:6px}
.gc{display:block;border:2px solid #1a1a1a;border-radius:6px;padding:8px;margin-bottom:6px;text-align:center;font-family:var(--f-mono);color:#1a1a1a;text-decoration:none}
.gc:hover{box-shadow:0 2px 10px rgba(13,27,42,.25)}.gx{opacity:.85}.gn{font-weight:700;font-size:.78rem}.ex{font-size:.6rem;font-style:italic;opacity:.75}
.gv{font-weight:700;font-size:1.2rem}.gv small{font-size:.6rem;font-weight:400}.gl{font-size:.7rem}.gf{display:flex;justify-content:space-between;font-size:.55rem;opacity:.75}
.seta{text-align:right;font-size:.8rem;font-weight:600;margin-top:4px}.seta p{margin:0}details{margin:.6rem 0}summary{cursor:pointer;color:var(--sky);font-weight:600}
.txt p,.txt li{font-size:.92rem}.cap p{font-size:.82rem;color:var(--ink-soft);margin:.35rem 0}
@media(max-width:700px){.grade{flex-direction:column}.gcol{width:100%}.regua{flex-wrap:wrap}.rg{flex:1 1 33%}}
.wleg-row{display:flex;flex-wrap:wrap;gap:.4rem;margin:.6rem 0 .5rem;font-size:.72rem}
.wleg{padding:.2rem .55rem;border-radius:999px;border:1px solid rgba(13,27,42,.25);font-weight:600}
.wleg-nd{background:#F1F5F9;border:1px dashed #94A3B8;color:#64748B;font-weight:500}
.worldwrap{overflow-x:auto;border-bottom:2px solid #1a1a1a;padding-bottom:10px}
.worldgrid{display:grid;grid-template-columns:repeat(26,minmax(36px,1fr));grid-auto-rows:minmax(52px,auto);gap:3px;min-width:1150px}
.seriesgrid{display:grid;grid-template-columns:repeat(26,minmax(36px,1fr));gap:3px;min-width:1150px;margin-top:4px}
.wgt{border-radius:5px;display:flex;align-items:center;justify-content:center;font-family:var(--f-mono);font-size:.6rem;font-weight:700;color:#94A3B8;background:#F1F5F9;border:1px dashed #CBD5E1}
.wgc{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;border:1.5px solid #1a1a1a;border-radius:5px;padding:2px;text-align:center;font-family:var(--f-mono);color:#1a1a1a;text-decoration:none;font-size:.56rem;line-height:1.1}
.wgc:hover{box-shadow:0 6px 16px rgba(13,27,42,.35);position:relative;z-index:3}
.wgc .wn{font-weight:700;font-size:.62rem}.wgc .wv{font-weight:700;font-size:.78rem}.wgc .wv small{font-weight:400;font-size:.55rem}
.wgc .wp{font-size:.52rem;opacity:.85}
@media(max-width:700px){.worldgrid,.seriesgrid{grid-template-columns:repeat(26,minmax(30px,1fr))}}
.celw{overflow-x:auto}.cels{position:relative;width:1106px;margin:0 auto}.ce{cursor:pointer;outline:none}.ce rect{stroke:#fff;stroke-width:2.5}.ce:hover rect,.ce:focus-visible rect{stroke:#0D1B2A}.g .cc{fill:#0D1B2A}.cz{fill:#CBD2DA;stroke:#AEB8C3}.g .czt{fill:#4B5563;font-size:10.5px;font-weight:700}
#aberto{position:absolute;z-index:5;width:250px;border:2px solid #1a1a1a;border-radius:8px;padding:14px 12px;text-align:center;font-family:var(--f-mono);color:#1a1a1a;box-shadow:0 10px 28px rgba(13,27,42,.35);pointer-events:none}#aberto .gn{font-weight:700;font-size:.98rem}#aberto .gz{font-size:.74rem;margin-top:2px}#aberto .gv{font-weight:700;font-size:1.6rem}#aberto .gv small{font-size:.8rem;font-weight:400}#aberto .gl{font-size:.92rem}#aberto .gf{display:flex;justify-content:space-between;font-size:.74rem;margin-top:3px}
.fil{display:flex;gap:10px;align-items:stretch;border:1px solid #B8C4D0;border-radius:9px;margin-top:8px;overflow:hidden}.fil b{color:#fff;padding:10px 14px;display:flex;align-items:center;width:150px;flex:none}.fil div{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:8px}.fil span{width:54px;height:46px;display:grid;place-items:center;border-radius:6px;background:#CBD2DA;border:1px solid #AEB8C3;color:#4B5563;font:700 .8rem var(--f-mono)}
@media(max-width:760px){.fil{flex-direction:column;gap:0}.fil b{width:auto}}
.g text{font:12px Inter,sans-serif;fill:#3D5166}.g .fo{font-weight:600;fill:#0D1B2A}.zl{font-size:11px!important}.g .cc{fill:#0D1B2A}.g .czt{fill:#4B5563;font-size:10.5px;font-weight:700}.nota{color:#3D5166;font-size:.84rem;margin:10px 0 0}
#tab30{width:min(1156px,96vw);margin:1.2rem 0 1.6rem 50%;transform:translateX(-50%)}
"""

# o quadrado abre com os dados completos (ao passar o mouse, clicar ou pelo teclado), no idioma escolhido
JS_TAB30 = """<script>(()=>{let fixa=null;const el=i=>document.getElementById(i),fecha=()=>{fixa=null;const c=el('aberto');if(c)c.hidden=true};
const abre=e=>{const cx=el('aberto'),w=el('celw'),T=TXT[document.documentElement.lang]||TXT.en,d=T.cel[e.dataset.cel];cx.style.background=d[5];cx.innerHTML=`<div class="gn">${d[0]}</div><div class="gz">${d[6]}</div><div class="gv">${d[1]} <small>(${d[2]})</small></div><div class="gl">${d[3]}</div><div class="gl">${d[4]}</div><div class="gf"><span>${T.tend}</span><span>${T.cen}</span></div>`;cx.hidden=false;
 const lo=w.scrollLeft+4,hi=w.scrollLeft+w.clientWidth-cx.offsetWidth-4;cx.style.left=Math.max(lo,Math.min(hi,e.dataset.x-cx.offsetWidth/2))+'px';cx.style.top=Math.max(4,Math.min(1006-cx.offsetHeight,e.dataset.y-cx.offsetHeight/2))+'px'};
const ce=q=>q.target.closest&&q.target.closest('.ce'),alterna=e=>{if(fixa==e)fecha();else{fixa=e;abre(e)}};
document.addEventListener('pointerover',q=>{if(q.pointerType=='mouse'&&!fixa){const e=ce(q);if(e)abre(e);else if(el('aberto'))el('aberto').hidden=true}});
document.addEventListener('click',q=>{const e=ce(q);if(e)alterna(e);else if(fixa)fecha()});
document.addEventListener('keydown',q=>{if(q.key=='Escape')fecha();const e=ce(q);if(e&&(q.key=='Enter'||q.key==' ')){q.preventDefault();alterna(e)}});
el('langSelect').addEventListener('change',fecha)})();</script>
"""


def main() -> None:
    sys.path.insert(0, str(Path(__file__).parent / "home"))
    from montar_home import posicoes, tabela30  # a tabela dos 33 países, a mesma do quadro da home
    reg = carregar(); pos = posicoes({p["iso"]: p for p in reg["paises"]}); todos = pd.DataFrame(reg["paises"]); assert len(todos) == 33
    df = todos[todos.iso.isin(CODIGOS)].copy(); assert len(df) == len(CODIGOS)
    home = dicionario_home(); txt = {}
    for i, l in enumerate(IDIOMAS):
        tab30, cel = tabela30(reg, pos, l)
        txt[l] = {**home[l], "tab30": f'<div class="card">{tab30}</div>', "cel": cel, "tend": t("tendencia_label_curto", l), "cen": t("cenario_label_curto", l), "todos": T["todos"][i],
                  "titulo": t("narayama_subtitulo", l), "intro": md(t("tabela_geracional_intro", l)), "expl": md(t("n_star_explicacao_curta", l)),
                  "regua": regua(l), "ler_lbl": t("como_ler_nstar_expander_label", l), "ler": md(t("narayama_info", l)) + md(t("ler_renovacao_insuficiente", l)),
                  "tg_h": t("tabela_geracional_header", l),
                  "tg_cap": "".join(md(tm.RESUMO[i] if k == "projecoes_resumo_curto" else t(k, l)) for k in ("n_obs_nota_publica", "tabela_geracional_caption_mapa", "farol_provisorio_caption", "projecoes_resumo_curto", "estoque_nao_e_fluxo")),
                  "calc_lbl": t("como_calculamos_expander_label", l), "calc": md(tm.caption(l)),
                  "grade": mapa_mundo(todos, l), "tab_h": t("n_star_header_destaque", l).replace("\\*", "*"), "tabela": tabela(df, l), "tab_cap": md(t("n_obs_nota_publica", l)),
                  "barras": barras(df, l), "glo_h": t("glossario_header", l), "glo_cap": md(t("glossario_intro", l)), "glo": md(tm.glossario(l))}
    p = txt["pt"]
    corpo = f"""<p class="eyebrow" data-i18n="hero_eyebrow">{html.escape(p["hero_eyebrow"])}</p>
<h1 data-i18n="tg_h">{html.escape(p["tg_h"])}</h1>
<div id="tab30" data-i18n="tab30">{p["tab30"]}</div>
<div class="txt" data-i18n="intro">{p["intro"]}</div><div class="txt" data-i18n="expl">{p["expl"]}</div>
<div data-i18n="regua">{p["regua"]}</div>
<details open><summary data-i18n="ler_lbl">{html.escape(p["ler_lbl"])}</summary><div class="txt" data-i18n="ler">{p["ler"]}</div></details>
<div class="cap" data-i18n="tg_cap">{p["tg_cap"]}</div>
<details><summary data-i18n="calc_lbl">{html.escape(p["calc_lbl"])}</summary><div class="cap" data-i18n="calc">{p["calc"]}</div></details>
<div class="card" data-i18n="grade">{p["grade"]}</div>
<p><a href="/paises/" data-i18n="todos">{html.escape(p["todos"])}</a></p>
<h2 data-i18n="tab_h">{html.escape(p["tab_h"])}</h2>
<div class="card" data-i18n="tabela">{p["tabela"]}</div><div class="cap" data-i18n="tab_cap">{p["tab_cap"]}</div>
<div class="card" data-i18n="barras">{p["barras"]}</div>
<h2 data-i18n="glo_h">{html.escape(p["glo_h"])}</h2><div class="cap" data-i18n="glo_cap">{p["glo_cap"]}</div><div class="txt" data-i18n="glo">{p["glo"]}</div>"""
    pagina = moldura("Tabela Geracional de Narayama | Narayama.live",
                     "Tabela Geracional de Narayama: mapa-múndi com os 33 países do AINU, seu Índice de Narayama Sistêmico (N*), farol institucional e população; os demais países e territórios do mundo aguardam dado.",
                     f"{BASE_URL}/tabela-geracional/", corpo, txt).replace("</style>", CSS_EXTRA + "</style>", 1).replace("<script data-goatcounter", JS_TAB30 + "<script data-goatcounter", 1)
    assert JS_TAB30 in pagina
    PAGINA.parent.mkdir(parents=True, exist_ok=True); PAGINA.write_bytes(pagina.encode("utf-8"))
    mapa = RAIZ / "landing" / "narayama-live" / "sitemap.xml"; s = mapa.read_text(encoding="utf-8")
    if "/tabela-geracional/" not in s:
        s = s.replace("\n</urlset>", f"\n  <url>\n    <loc>{BASE_URL}/tabela-geracional/</loc>\n    <lastmod>{reg['atualizado_em']}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.9</priority>\n  </url>\n</urlset>")
        mapa.write_text(s, encoding="utf-8")
    print(f"narayama.live/tabela-geracional: {len(df)} países, {len(IDIOMAS)} idiomas, {len(pagina) // 1024} KB")


if __name__ == "__main__":
    main()
