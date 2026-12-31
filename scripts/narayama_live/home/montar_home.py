"""Home do narayama.live (29/12/2026) nos 9 idiomas: / (pt) e /en/, /es/, /fr/, /it/, /zh/, /ja/, /ko/, /fi/, com SEO por idioma; e, em cada idioma, a página
grafico-geracional/. A home tem dois quadros (Tabela Geracional com o Brasil em destaque e o miolo do gráfico), as explicações e as publicações (desenho do autor).
Lê dados.json (dados.py), planeta.json (planeta.py), textos.py, textos_base.json e o registro único do N*. Os números comuns ficam em landing/narayama-live/home/dados.js.
Uso: python scripts/narayama_live/home/montar_home.py"""
import hashlib, html, json, re, sys, unicodedata
from datetime import date
from pathlib import Path
import pandas as pd
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path[:0] = [str(AQUI), str(RAIZ), str(RAIZ / "scripts" / "narayama_live")]
from gerar_paises import BANDEIRA, COR, T as TP, data_fmt, slug  # noqa: E402
from src.i18n import NOMES_PAISES, ZONAS, sem_dado, sufixo_milhoes, t  # noqa: E402
from src.registro_n import carregar  # noqa: E402
from src.i18n_reino_unido import marcado, nota  # noqa: E402
from tabela_celulas import montar, posicoes  # noqa: E402
from quadros import explicacao, grafico, mini  # noqa: E402
from textos import GENT, HTML, IDIOMAS, JS, LOCALE, QUADROS, SEO, TAB  # noqa: E402

BASE = "https://narayama.live"; SITE = RAIZ / "landing" / "narayama-live"
PUBLICADA = date(2026, 12, 31)  # data desta versão da home (sitemap e dados estruturados)
VIRGULA = {"pt", "es", "fr", "it", "fi"}; CJK = {"zh", "ja", "ko"}
UN = {"pt": ["bilhão", "bilhões", "milhão", "milhões", "mil"], "en": ["billion", "billion", "million", "million", "thousand"], "es": ["mil millones", "mil millones", "millón", "millones", "mil"],
      "fr": ["milliard", "milliards", "million", "millions", "mille"], "it": ["miliardo", "miliardi", "milione", "milioni", "mila"], "fi": ["miljardi", "miljardia", "miljoona", "miljoonaa", "tuhatta"],
      "zh": ["亿", "万"], "ja": ["億", "万"], "ko": ["억", "만"]}
EIXO = {"pt": [" bi", " mi", " mil"], "en": ["B", "M", "K"], "es": [" mil M", " M", " mil"], "fr": [" Md", " M", " k"], "it": [" mld", " mln", " mila"], "fi": [" mrd", " milj.", " t."]}
HAB = {"pt": [" de habitantes", " habitantes"], "en": [" inhabitants"] * 2, "es": [" de habitantes", " habitantes"], "fr": [" d'habitants", " habitants"], "it": [" di abitanti", " abitanti"],
       "fi": [" asukasta"] * 2, "zh": ["人"] * 2, "ja": ["人"] * 2, "ko": [" 명"] * 2}
GRAF = "grafico-geracional/"
url = lambda l, s="": (f"{BASE}/" if l == "pt" else f"{BASE}/{l}/") + s


def dados():
    """Séries comuns aos idiomas: 1800-1949 Gapminder v7 / HYDE 3.3 via Our World in Data; 1950-2024 medido; depois, motor do AINU."""
    d = json.loads((AQUI / "dados.json").read_text(encoding="utf-8")); reg = carregar(); P = d["paises"]
    for p in reg["paises"]:
        q = P[p["iso"]]; assert (q["n"], q["z"]) == (p["n_estrela"], p["zona_sigla"]), f'{p["iso"]}: N* do registro mudou; rode scripts/narayama_live/home/dados.py e planeta.py'
    d["atual"] = reg["atualizado_em"]
    o = pd.read_csv(AQUI / "fontes/owid_population_1800_1949.csv"); h = {c: g.set_index("year").population_historical / 1e6 for c, g in o.groupby("code")}
    antes = lambda c: [round(float(h[c][a]), 4) for a in range(1800, 1950)]
    pl = json.loads((AQUI / "planeta.json").read_text(encoding="utf-8"))["planeta"]; assert abs(pl[0] / d["mundo"][74] - 1) < 1e-3
    d["mundo"] = antes("OWID_WRL") + d["mundo"] + pl[1:]
    for i, p in P.items(): p["pop"] = (antes(i) if i in h else [None] * 150) + p["pop"]; assert len(p["pop"]) == 451 and p["ext"] and p["inicio"], i
    ru = antes("GBR") + d["antes_ru"]  # total do Reino Unido até 1970, antes das séries dos seus quatro países
    d["s30"] = [round(sum(p["pop"][k] or 0 for p in P.values()) + (ru[k] if k < 171 else 0), 2) for k in range(451)]; assert len(d["mundo"]) == 451
    for k, n in (("s30a", "popmeta"), ("s30b", "popb")): d[k] = [round(sum(p[n][j] for p in P.values()), 2) for j in range(227)]
    usa = ("slug", "n", "z", "teto", "bate", "inicio", "hist", "tend", "meta", "popb", "ext", "ida", "razao", "popmeta", "pop")
    js = {k: d[k] for k in ("lim", "mundo", "s30", "s30a", "s30b")} | {"cor": COR, "paises": {i: {k: p[k] for k in usa} | {"milhoes": p["pop"][224]} for i, p in P.items()}}
    return d, reg, js, [h["OWID_WRL"][a] for a in (0, 1000, 1800)] + [d["mundo"][224]]


def cabeca(l, k, s=""):
    """s: caminho da página dentro do idioma (vazio = home)."""
    titulo, desc = (JS["t_all"][k] + " | Narayama.live", JS["s_all"][k]) if s else (SEO["title"][k], SEO["desc"][k])
    q = lambda c: html.escape(SEO[c][k]); alt = "".join(f'<link rel="alternate" hreflang="{x}" href="{url(x, s)}">' for x in IDIOMAS) + f'<link rel="alternate" hreflang="x-default" href="{url("pt", s)}">'
    kws = [x.strip() for x in SEO["kw"][k].split(",")]; eu = {"@type": "Person", "name": "Itiberê L. G. C. Muarrek"}
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": BASE + "/#site", "name": "Narayama.live", "url": BASE + "/", "inLanguage": IDIOMAS, "publisher": eu},
        {"@type": "WebPage", "@id": url(l, s), "url": url(l, s), "name": titulo, "description": desc, "inLanguage": l, "isPartOf": {"@id": BASE + "/#site"}, "keywords": kws, "dateModified": PUBLICADA.isoformat(), "primaryImageOfPage": BASE + "/og-image.jpg"},
        {"@type": "Dataset", "name": titulo.split(" | ")[0], "description": desc, "url": url(l, s), "creator": eu, "keywords": kws, "inLanguage": l, "isAccessibleForFree": True, "temporalCoverage": "1800/2250", "dateModified": PUBLICADA.isoformat(),
         "license": "https://creativecommons.org/licenses/by/4.0/", "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": "https://raw.githubusercontent.com/itibere-muarrek/Ainu-Narayama/main/data/publicado/n_estrela.csv"}}]}
    # idioma: ?lang= vale primeiro; depois o já escolhido; depois o do navegador (só na raiz, e não para buscadores)
    vai = ("(function(){var S=%s,P='%s',q=new URLSearchParams(location.search).get('lang'),s=null;try{s=localStorage.getItem('narayama_lang')}catch(e){}"
           "var b=(navigator.language||'').slice(0,2),l=S.indexOf(q)>=0?q:P!='pt'?P:/bot|crawl|spider|slurp|preview/i.test(navigator.userAgent)?P:S.indexOf(s)>=0?s:S.indexOf(b)>=0?b:'pt';"
           "try{if(q==l||P!='pt')localStorage.setItem('narayama_lang',l)}catch(e){}if(l!=P)location.replace((l=='pt'?'/':'/'+l+'/')+'%s'+location.hash)})();") % (json.dumps(IDIOMAS), l, s)
    og = "".join(f'<meta property="og:locale:alternate" content="{x}">' for x in SEO["og"] if x != SEO["og"][k])
    return f"""<!DOCTYPE html>
<html lang="{l}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><script>{vai}</script>
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="keywords" content="{q("kw")}">
<meta name="author" content="Itiberê Muarrek"><meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url(l, s)}">
{alt}
<link rel="icon" type="image/png" href="/Narayama_icon.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="Narayama.live"><meta property="og:url" content="{url(l, s)}"><meta property="og:locale" content="{SEO["og"][k]}">{og}
<meta property="og:title" content="{html.escape(titulo)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:image" content="{BASE}/og-image.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{html.escape(titulo)}"><meta name="twitter:description" content="{html.escape(desc)}"><meta name="twitter:image" content="{BASE}/og-image.jpg">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>"""


def sitemap():
    m = SITE / "sitemap.xml"; s = m.read_text(encoding="utf-8")
    s = re.sub(r"\s*<url>\s*<loc>https://narayama\.live/(?:[a-z]{2}/)?(?:grafico-geracional/)?</loc>.*?</url>", "", s, flags=re.S).replace(' xmlns:xhtml="http://www.w3.org/1999/xhtml"', "")
    novos = ""
    for c, prio in (("", "1.0"), (GRAF, "0.9")):
        alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{x}" href="{url(x, c)}"/>' for x in IDIOMAS) + f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{url("pt", c)}"/>'
        novos += "".join(f"\n  <url>\n    <loc>{url(l, c)}</loc>\n    <lastmod>{PUBLICADA.isoformat()}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>{prio}</priority>{alt}\n  </url>" for l in IDIOMAS)
    s = re.sub(r'(<urlset xmlns="[^"]+")>', lambda q: q[1] + ' xmlns:xhtml="http://www.w3.org/1999/xhtml">' + novos, s, count=1); m.write_bytes(s.encode("utf-8"))


def formato(l):
    """Número com as casas e os separadores do idioma."""
    def v(x, c=2):
        s = f"{x:,.{c}f}"; return s.translate(str.maketrans(",.", ("." if l in ("pt", "es", "it") else "\u00a0") + ",")) if l in VIRGULA else s
    return v


def zonas(l):
    return {s: re.sub(r"\s*\((?:PEC|PEA|PEEC)\)", "", next(n for z, n in ZONAS.items() if f"({s})" in z or (s == "TA" and "Acelerada" in z) or (s == "TP" and "Populacional" in z))[l]) for s in COR}


def tabela30(reg, pos, l):
    """Tabela Geracional dos países no idioma (HTML e dados dos quadrados); usada também por gerar_tabela_geracional.py."""
    k = IDIOMAS.index(l); nomes = {p["iso"]: marcado(p["iso"], l) for p in reg["paises"]}
    return montar(reg["paises"], COR, pos, {"tab": {c: x[k] for c, x in TAB.items()}, "zn": zonas(l), "nomes": nomes, "v": formato(l), "mi": sufixo_milhoes(l).strip(), "sd": sem_dado(l), "atual": t("atual_label", l), "nota": nota(l), "tg": t("tabela_geracional_header", l)})


def main():
    d, reg, js, A = dados(); P = d["paises"]; base = json.loads((AQUI / "textos_base.json").read_text(encoding="utf-8")); pos = posicoes({p["iso"]: p for p in reg["paises"]})
    bruto = "const DADOS=" + json.dumps(js, ensure_ascii=False, separators=(",", ":")) + ";\n"; (SITE / "home").mkdir(exist_ok=True); (SITE / "home/dados.js").write_bytes(bruto.encode("utf-8"))
    ver = hashlib.sha256(bruto.encode()).hexdigest()[:10]; modelos = [(s, (AQUI / f).read_text(encoding="utf-8")) for s, f in (("", "modelo_home.html"), (GRAF, "modelo_grafico.html"))]; pubs = json.loads((AQUI / "publicacoes.json").read_text(encoding="utf-8"))
    for k, l in enumerate(IDIOMAS):
        v = formato(l)
        def pop(m, c):  # população por extenso, no idioma
            if l in CJK: return f"{v(m / 100, 1)}{UN[l][0]}" if m >= 100 else f"{v(m * 100, 0)}{UN[l][1]}"
            return f"{v(m / 1000, c)} {UN[l][1]}" if m >= 1000 else f"{v(m, 0)} {UN[l][3]}"
        zn = zonas(l)
        fx = {"PEC": JS["fx_lo"][k].format(x=v(.71)), **{s: JS["fx_md"][k].format(x=v(a), y=v(b)) for s, a, b in (("TA", .71, .9), ("PEA", .9, 1.4), ("TP", 1.4, 2))}, "PEEC": JS["fx_hi"][k].format(x=v(2))}
        nomes = {i: NOMES_PAISES[i][l] for i in P}
        tabela, cel = tabela30(reg, pos, l)
        ordem = sorted(nomes.items(), key=lambda q: unicodedata.normalize("NFKD", q[1]).encode("ascii", "ignore").decode().lower() if l not in CJK else q[1])
        tx = {"id": l, "loc": LOCALE[k], "cjk": l in CJK, "u": UN[l], "e": EIXO.get(l), "hab": HAB[l], "nomes": nomes, "gent": GENT.get(l, {}),
              "t": {c: x[k] for c, x in JS.items() if not c.startswith("fx_") and c != "hab"} | {"tend": t("tendencia_label_curto", l), "cen": t("cenario_label_curto", l)}, "d": {"zn": zn, "fx": fx}}
        sub = {c: x[k] for c, x in HTML.items() if x} | {c: JS[c][k] for c in ("t_all", "s_all")}
        a = dict(zip(("a1", "a1000", "a1800"), (pop(round(x, -1), 1) for x in A[:3]))) | {"a2024": pop(A[3], 1)}
        for c in ("ant1_p", "ant2_p"): sub[c] = sub[c].format(**a)
        sub["nota2"] = sub["nota2"].format(data=data_fmt(d["atual"], l), owid='<a href="https://ourworldindata.org/population-sources">Our World in Data</a>')
        sub |= {"IDIOMAS": "".join(f'<option value="{x}"{" selected" if x == l else ""}>{BANDEIRA[x]}</option>' for x in IDIOMAS), "OPCOES": "".join(f'<option value="{i}">{html.escape(marcado(i, l))}</option>' for i, n in ordem),
                "NOTARU": html.escape(nota(l)), "CASA": url(l)[len(BASE):], "GRAFICO": url(l, GRAF)[len(BASE):], "ISOS": json.dumps(list(P)),
                "todos": TP["todos"][k], "EYE": base[l]["hero_eyebrow"], "TITULO": base[l]["n_hero_title"], "DESC": base[l]["n_foot_desc"], "AINU": base[l]["n_foot_ainu"], "CONVITE": base[l]["review_invite"],
                "NOTAIA": "" if l == "pt" else f'<p>{base[l]["ai_translation_note"]}</p>', "L": l, "VER": ver, "TEXTOS": json.dumps(tx, ensure_ascii=False, separators=(",", ":"))}
        q = pubs["textos"][l]; e1, e2 = explicacao(JS["s_all"][k], HTML["nota1"][k]); g = {"js": js, "zn": zn, "nomes": nomes, "t": tx["t"], "v": v, "e": EIXO.get(l), "u": UN[l], "titulo": JS["t_all"][k]}
        sub |= {c: x[k] for c, x in QUADROS.items()} | {"n_l1": base[l]["n_l1"], "n_l2": base[l]["n_l2"], "n_cta": q["n_cta"], "papers_title": q["papers_title"], "EXPL1": e1, "EXPL2": e2, "MINI": mini(tabela, cel["BRA"]),
                "FAIXAS": "".join(f'<span><i style="background:{COR[s]}"></i>{zn[s]}<em>{fx[s]}</em></span>' for s in ("PEC", "TA", "PEA", "TP", "PEEC")), "FUNDO": grafico(g, "fundo", l), "MIOLO": grafico(g, "miolo", l),
                "PUBS": re.sub(r"\[\[(\w+)\]\]", lambda m: q[m[1]], pubs["molde"])}
        usadas = {"CABECA"}
        for s, modelo in modelos:
            sub["CABECA"] = cabeca(l, k, s); usadas |= set(re.findall(r"\[\[(\w+)\]\]", modelo)); pagina = re.sub(r"\[\[(\w+)\]\]", lambda m: sub[m[1]], modelo)
            f = SITE / ("" if l == "pt" else l) / s / "index.html"; f.parent.mkdir(exist_ok=True); f.write_bytes(pagina.encode("utf-8")); print(l, s or "home", len(pagina.encode()) // 1024, "KB")
        assert usadas == set(sub), usadas ^ set(sub)
    sitemap(); print("home/dados.js", len(bruto) // 1024, "KB; sitemap com os 9 idiomas")


if __name__ == "__main__": main()
