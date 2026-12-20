"""
narayama.live/tabela-geracional/: a página do aplicativo público (app/narayama_live/app.py) como página estática, sem servidor.

Mesmo conteúdo do aplicativo, nos 9 idiomas, com os textos de src/i18n.py: régua das 5 zonas, "Como ler o N*", Tabela Geracional
dos 12 países (N* e farol, população atual e em 2074 pela tendência → cenário), tabela e gráfico do N*, glossário resumido.
N*, zona, farol e população vêm do registro único; P_tendência e P_eq, de data/raw/convergencia_un.csv (como no aplicativo).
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
from src.config import (CODIGO_DDI_POR_PAIS, LIMIARES_5_ZONAS_NORMALIZADOS as LIM, PAISES_ADICIONAIS_NARAYAMA_LIVE,  # noqa: E402
                        PAISES_DESTAQUE_NARAYAMA_LIVE, PAISES_EXEMPLO_ZONAS_NARAYAMA_LIVE)
from src.i18n import glossario_markdown, nome_pais, nome_zona, sem_dado, sufixo_milhoes, t  # noqa: E402
from src.registro_n import carregar  # noqa: E402

_t = t
t = lambda chave, lang: _t(chave, lang).replace("\\*", "*") if "\\*" in _t(chave, lang) and chave not in MD_KEYS else _t(chave, lang)
MD_KEYS = {"narayama_intro", "n_star_explicacao_curta", "narayama_info", "ler_renovacao_insuficiente", "n_obs_nota_publica", "narayama_caption_grade",
           "farol_provisorio_caption", "projecoes_resumo_curto", "estoque_nao_e_fluxo", "caption_arrow_narayama", "glossario_intro", "indice_narayama_seta"}

PAGINA = RAIZ / "landing" / "narayama-live" / "tabela-geracional" / "index.html"
CODIGOS = PAISES_DESTAQUE_NARAYAMA_LIVE + PAISES_EXEMPLO_ZONAS_NARAYAMA_LIVE + PAISES_ADICIONAIS_NARAYAMA_LIVE
VIRGULA = {"pt", "es", "fr", "it", "fi"}
ORDEM = ["PEEC", "TP", "PEA", "TA", "PEC"]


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


def grade(df: pd.DataFrame, lang: str) -> str:
    sd, mi = sem_dado(lang), sufixo_milhoes(lang); blocos = []
    for z in ORDEM:
        d = df[df.zona_sigla == z].sort_values("populacao_milhoes", ascending=False)
        if d.empty: continue
        cards = []
        for r in d.itertuples():
            ex = f'<div class="ex">({html.escape(t("exemplo_pedagogico_tag", lang))})</div>' if r.iso in PAISES_EXEMPLO_ZONAS_NARAYAMA_LIVE else ""
            pt_ = f"{n(r.p_tendencia, 0, lang)}{mi}" if pd.notna(r.p_tendencia) else sd
            pe = f"{n(r.p_eq, 0, lang)}{mi}" if pd.notna(r.p_eq) else sd
            ano = f"{r.ano_eq:.0f}" if pd.notna(r.ano_eq) else "2074"
            cards.append(f'<a class="gc{" gx" if ex else ""}" href="/pais/{slug(r.nome)}/" style="background:{COR[z]}">'
                         f'<div class="gn">{html.escape(nome_pais(r.iso, lang))} ({CODIGO_DDI_POR_PAIS.get(r.iso, "?")})</div>{ex}'
                         f'<div class="gv">{n(r.n_estrela, 2, lang)}<small> ({r.farol or sd})</small></div>'
                         f'<div class="gl">{html.escape(t("atual_label", lang))}: {n(r.populacao_milhoes, 0, lang)}{mi}</div>'
                         f'<div class="gl">{ano}: {pt_} → {pe}</div>'
                         f'<div class="gf"><span>{html.escape(t("tendencia_label_curto", lang))}</span><span>{html.escape(t("cenario_label_curto", lang))}</span></div></a>')
        blocos.append(f'<div class="gcol"><div class="gh">{html.escape(nome_zona(d.zona.iloc[0], lang))} ({len(d)})</div>{"".join(cards)}</div>')
    return f'<div class="grade">{"".join(blocos)}</div><div class="seta">{md(t("indice_narayama_seta", lang))}</div>'


def tabela(df: pd.DataFrame, lang: str) -> str:
    tag = t("exemplo_pedagogico_tag", lang); lin = []
    for r in df.sort_values("n_estrela").itertuples():
        nome = nome_pais(r.iso, lang) + (f" ({tag})" if r.iso in PAISES_EXEMPLO_ZONAS_NARAYAMA_LIVE else "")
        lin.append(f'<tr><td><a href="/pais/{slug(r.nome)}/">{html.escape(nome)}</a></td><td class="r">{n(r.n_estrela, 2, lang)}{f"({r.farol})" if r.farol else ""}</td>'
                   f'<td>{html.escape(nome_zona(r.zona, lang))}</td></tr>')
    return (f'<table><thead><tr><th>{html.escape(t("col_pais", lang))}</th><th class="r">N*</th><th>{html.escape(t("col_status", lang))}</th></tr></thead>'
            f'<tbody>{"".join(lin)}</tbody></table>')


def barras(df: pd.DataFrame, lang: str) -> str:
    d = df.sort_values("n_estrela"); W, L, R, h = 640, 150, 50, 24; H = len(d) * h + 10; mx = max(2.2, float(d.n_estrela.max()) * 1.05)
    x = lambda v: L + v / mx * (W - L - R); g = []
    for z, (a, b) in {"PEC": (0, .7071), "TA": (.7071, .9), "PEA": (.9, 1.4), "TP": (1.4, 2.0), "PEEC": (2.0, mx)}.items():
        g.append(f'<rect x="{x(a):.1f}" y="0" width="{x(min(b, mx)) - x(a):.1f}" height="{H}" fill="{COR[z]}" opacity=".35"/>')
    for i, r in enumerate(d.itertuples()):
        y = 5 + i * h
        g.append(f'<text x="{L - 8}" y="{y + 15}" class="ax" text-anchor="end">{html.escape(nome_pais(r.iso, lang))}</text>'
                 f'<rect x="{L}" y="{y + 4}" width="{x(r.n_estrela) - L:.1f}" height="{h - 9}" rx="3" fill="{"#1B6CA8" if r.farol == "+" else "#5d7a94" if r.farol else "#9aa9b6"}"/>'
                 f'<text x="{x(r.n_estrela) + 5:.1f}" y="{y + 15}" class="lb">{n(r.n_estrela, 2, lang)}{f" ({r.farol})" if r.farol else ""}</text>')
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
"""


def main() -> None:
    reg = carregar(); df = pd.DataFrame(reg["paises"]); df = df[df.iso.isin(CODIGOS)].copy(); assert len(df) == len(CODIGOS)
    conv = pd.read_csv(RAIZ / "data" / "raw" / "convergencia_un.csv").rename(columns={"pais_codigo": "iso"})[["iso", "p_eq", "ano_eq", "p_tendencia"]]
    df = df.merge(conv, on="iso", how="left")
    home = dicionario_home(); txt = {}
    for i, l in enumerate(IDIOMAS):
        txt[l] = {**home[l], "todos": T["todos"][i],
                  "titulo": t("narayama_subtitulo", l), "intro": md(t("narayama_intro", l)), "expl": md(t("n_star_explicacao_curta", l)),
                  "regua": regua(l), "ler_lbl": t("como_ler_nstar_expander_label", l), "ler": md(t("narayama_info", l)) + md(t("ler_renovacao_insuficiente", l)),
                  "tg_h": t("tabela_geracional_header", l),
                  "tg_cap": "".join(md(t(k, l)) for k in ("n_obs_nota_publica", "narayama_caption_grade", "farol_provisorio_caption", "projecoes_resumo_curto", "estoque_nao_e_fluxo")),
                  "calc_lbl": t("como_calculamos_expander_label", l), "calc": md(t("caption_arrow_narayama", l)),
                  "grade": grade(df, l), "tab_h": t("n_star_header_destaque", l).replace("\\*", "*"), "tabela": tabela(df, l), "tab_cap": md(t("n_obs_nota_publica", l)),
                  "barras": barras(df, l), "glo_h": t("glossario_header", l), "glo_cap": md(t("glossario_intro", l)), "glo": md(glossario_markdown(l, apenas_resumido=True))}
    p = txt["pt"]
    corpo = f"""<p class="eyebrow" data-i18n="hero_eyebrow">{html.escape(p["hero_eyebrow"])}</p>
<h1 data-i18n="tg_h">{html.escape(p["tg_h"])}</h1>
<div class="txt" data-i18n="intro">{p["intro"]}</div><div class="txt" data-i18n="expl">{p["expl"]}</div>
<div data-i18n="regua">{p["regua"]}</div>
<details><summary data-i18n="ler_lbl">{html.escape(p["ler_lbl"])}</summary><div class="txt" data-i18n="ler">{p["ler"]}</div></details>
<div class="cap" data-i18n="tg_cap">{p["tg_cap"]}</div>
<details><summary data-i18n="calc_lbl">{html.escape(p["calc_lbl"])}</summary><div class="cap" data-i18n="calc">{p["calc"]}</div></details>
<div class="card" data-i18n="grade">{p["grade"]}</div>
<p><a href="/paises/" data-i18n="todos">{html.escape(p["todos"])}</a></p>
<h2 data-i18n="tab_h">{html.escape(p["tab_h"])}</h2>
<div class="card" data-i18n="tabela">{p["tabela"]}</div><div class="cap" data-i18n="tab_cap">{p["tab_cap"]}</div>
<div class="card" data-i18n="barras">{p["barras"]}</div>
<h2 data-i18n="glo_h">{html.escape(p["glo_h"])}</h2><div class="cap" data-i18n="glo_cap">{p["glo_cap"]}</div><div class="txt" data-i18n="glo">{p["glo"]}</div>"""
    pagina = moldura("Tabela Geracional de Narayama | Narayama.live",
                     "Tabela Geracional de Narayama: os 12 países do narayama.live por zona do Índice de Narayama Sistêmico (N*), com população atual e em 2074.",
                     f"{BASE_URL}/tabela-geracional/", corpo, txt).replace("</style>", CSS_EXTRA + "</style>", 1)
    PAGINA.parent.mkdir(parents=True, exist_ok=True); PAGINA.write_bytes(pagina.encode("utf-8"))
    mapa = RAIZ / "landing" / "narayama-live" / "sitemap.xml"; s = mapa.read_text(encoding="utf-8")
    if "/tabela-geracional/" not in s:
        s = s.replace("\n</urlset>", f"\n  <url>\n    <loc>{BASE_URL}/tabela-geracional/</loc>\n    <lastmod>{reg['atualizado_em']}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.9</priority>\n  </url>\n</urlset>")
        mapa.write_text(s, encoding="utf-8")
    print(f"narayama.live/tabela-geracional: {len(df)} países, {len(IDIOMAS)} idiomas, {len(pagina) // 1024} KB")


if __name__ == "__main__":
    main()
