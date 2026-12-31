"""
Monta as páginas do ainu.systems (desenho do autor, 20/12/2026) em landing/ainu-systems/.

Rodar da raiz do repositório:  python scripts/site_ainu/montar_site.py

Fonte:  site_ainu/home_base.html      dados, gráficos e textos em 9 idiomas. É o arquivo que os geradores atualizam
                                      (gerar_ranking_landing, gerar_coortes_landing, gerar_pressao_landing,
                                      gerar_curva_j_landing, atualizar_novidades). Depois de qualquer um deles, rode este.
        site_ainu/framework_{pt,en}.html   gerados por scripts/gerar_paginas_conceitos.py
        textos_home.py                     textos novos da home, 9 idiomas
Saída:  index.html; contribuicao/, pressao/, pesquisa/, simulacoes/ (9 idiomas);
        indice-narayama/, urss/, circularidade/, framework/ (pt e en); bloco CONCEITOS do sitemap.xml
"""
import html as H
import json
import os
import re
import runpy
import sys
import tempfile
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
FONTE = RAIZ / "site_ainu"
SITE = RAIZ / "landing" / "ainu-systems"
URL = "https://ainu.systems/"
DATA = date(2026, 12, 31)  # data desta versão das páginas (sitemap); atualizar ao publicar mudança de conteúdo
CONCEITOS = ("indice-narayama", "urss", "circularidade", "framework")
R = runpy.run_path(str(Path(__file__).resolve().parent / "restringir.py"), run_name="restringir")   # páginas restritas (21/12/2026)
SECOES = ("contribuicao", "pressao", "pesquisa", "simulacoes")
DESCR = {
    "contribuicao": "Quanto contribuem os adultos que criam filhos, os adultos sem filhos e os ascendentes, e quanto volta: conta completa por país (Itália, Coreia do Sul, Japão e Costa Rica).",
    "pressao": "Menos contribuintes para cada aposentado: como a queda da fecundidade passa de geração em geração, em quatro países.",
    "pesquisa": "As duas frentes de pesquisa do AINU.Systems: o Índice de Narayama (N*) e as Contas Nacionais por Nascimentos.",
    "simulacoes": "Simulações do AINU.Systems: trajetórias demográficas do N* e custo e valor da formação das novas gerações.",
}
# endereços antigos de seção (ainu.systems/#...) continuam funcionando
REDIRECIONA = """<script>
(function () {
  var d = {'#contribuicao': 'contribuicao/', '#cg-quem': 'contribuicao/#cg-quem', '#pressao': 'pressao/', '#pesquisa': 'pesquisa/', '#simulacoes': 'simulacoes/', '#framework': 'framework/'}[location.hash];
  if (d) location.replace(d.split('#')[0] + location.search + (d.split('#')[1] ? '#' + d.split('#')[1] : ''));
})();
</script>
"""


def construir(pasta: Path) -> None:
    """Roda os montadores, que gravam a versão intermediária em pasta."""
    os.environ["SITE_AINU_BUILD"] = str(pasta)
    sys.path.insert(0, str(AQUI))
    for nome in ("montar_home", "montar_circularidade", "montar_urss", "montar_n", "montar_secoes", "montar_en"):
        runpy.run_path(str(AQUI / f"{nome}.py"), run_name="__main__")


def cabeca(rota: str, h: str) -> str:
    """canonical, hreflang, Open Graph e dados estruturados das páginas internas."""
    slug, en = rota.split("/")[0], rota.endswith("/en")
    titulo = re.search(r"<title>(.*?)</title>", h, re.S).group(1)
    m = re.search(r'<meta name="description" content="([^"]*)"', h)
    desc = m.group(1) if m else DESCR[slug]
    u = f"{URL}{rota}/"
    x = "" if m else f'<meta name="description" content="{H.escape(desc)}">\n'
    x += f'<link rel="canonical" href="{u}">\n'
    if slug in CONCEITOS:
        x += "".join(f'<link rel="alternate" hreflang="{l}" href="{URL}{slug}/{e}">\n' for l, e in (("pt", ""), ("en", "en/"), ("x-default", "en/")))
        ld = FONTE / f"ld_{slug}_{'en' if en else 'pt'}.json"
        if slug == "framework":
            dados = re.search(r'<script type="application/ld\+json">(.*?)</script>', (FONTE / f"framework_{'en' if en else 'pt'}.html").read_text(encoding="utf-8"), re.S).group(1)
        elif ld.exists():
            dados = ld.read_text(encoding="utf-8")
        else:
            dados = json.dumps({"@context": "https://schema.org", "@type": "DefinedTerm", "name": titulo.split(" | ")[0], "description": desc, "url": u,
                                "inLanguage": "en" if en else "pt", "creator": {"@type": "Person", "name": "Itiberê L. G. C. Muarrek"}}, ensure_ascii=False, indent=2)
        x += f'<script type="application/ld+json">\n{dados.strip()}\n</script>\n'
    x += (f'<meta property="og:type" content="article">\n<meta property="og:url" content="{u}">\n<meta property="og:title" content="{titulo}">\n'
          f'<meta property="og:description" content="{desc}">\n<meta property="og:image" content="{URL}og-image.jpg">\n')
    return x


def finalizar(rota: str, h: str, contador: str) -> str:
    """Da versão intermediária para a publicada: endereços limpos, imagens em arquivo, cabeçalho e contador."""
    raiz = "../" * (rota.count("/") + 1) if rota else ""
    h = re.sub(r'<meta name="robots" content="noindex">', "", h)
    h = h.replace("RASCUNHO · ", "").replace("DRAFT · ", "")
    for nome in ("Ainu-transparente.png", "framework-icon.png"):
        h = h.replace(f'src="@@{nome}"', f'src="{raiz}{nome}"')
    # links: pasta/index.html -> pasta/ ; https://ainu.systems/x/ -> relativo
    h = re.sub(r'(href=\\?["\'])((?:\./|(?:\.\./)*)(?:[\w-]+/)*)index\.html', lambda m: m.group(1) + (m.group(2) or "./"), h)
    h = h.replace('href="./', 'href="').replace('href=\\"./', 'href=\\"')
    h = re.sub(r'(href=\\?["\'])https://ainu\.systems/((?:papers|novidades|metodo-paper3|perfis-nta|ivat|contribuicao|pressao)/|Ainu\.png)', rf"\g<1>{raiz}\2", h)
    h = h.replace("(en\\/)?index\\.html/, '$1/' + (lang === 'pt' ? '' : 'en/') + 'index.html')", "(en\\/)?/, '$1/' + (lang === 'pt' ? '' : 'en/'))")
    if rota:
        h = h.replace("</title>", "</title>\n" + cabeca(rota, h), 1)
        if 'rel="icon"' not in h:
            h = h.replace("</title>", f'</title>\n<link rel="icon" type="image/png" href="{raiz}Ainu.png">', 1)
    else:
        h = h.replace("<body>", "<body>\n" + REDIRECIONA, 1)
    if rota.split("/")[0] in SECOES or not rota:
        h = h.replace("</body>", contador + "\n</body>", 1)
    restos = [x for x in re.findall(r"[^\s\"']*index\.html", re.sub(r"<!--.*?-->", "", h, flags=re.S)) if not x.startswith("http")]
    assert not restos, (rota, restos[:3])
    assert "RASCUNHO" not in h and "noindex" not in h and "@@" not in h, rota
    return h


def paginas() -> dict:
    """{caminho relativo: conteúdo} de todas as páginas montadas."""
    base = (FONTE / "home_base.html").read_text(encoding="utf-8")
    contador = re.search(r"<!-- Contador de visitas.*?</script>", base, re.S).group(0)
    rotas = [""] + list(SECOES) + [c + e for c in CONCEITOS for e in ("", "/en")]
    with tempfile.TemporaryDirectory() as t:
        construir(Path(t))
        return {(f"{r}/" if r else "") + "index.html": R["reescrever"](finalizar(r, (Path(t) / r / "index.html").read_text(encoding="utf-8"), contador))
                for r in rotas}


def sitemap(x: str) -> str:
    rotas = [(f"{c}/{e}", "0.8") for c in CONCEITOS if c not in R["RESTRITAS"] for e in ("", "en/")] + [(f"{s}/", "0.7") for s in SECOES]
    urls = "".join(f"  <url>\n    <loc>{URL}{r}</loc>\n    <lastmod>{DATA.isoformat()}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>{p}</priority>\n  </url>\n" for r, p in rotas)
    x = re.sub(r"  <!-- CONCEITOS-BEGIN -->.*?<!-- CONCEITOS-END -->\n", lambda _: f"  <!-- CONCEITOS-BEGIN -->\n{urls}  <!-- CONCEITOS-END -->\n", x, flags=re.S)
    return re.sub(rf"(<loc>{re.escape(URL)}</loc>\s*<lastmod>)[^<]*", rf"\g<1>{DATA.isoformat()}", x)


def gravar(destino: Path, texto: str) -> None:
    """Mantém o fim de linha que o arquivo já usa."""
    crlf = destino.exists() and b"\r\n" in destino.read_bytes()
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes((texto.replace("\n", "\r\n") if crlf else texto).encode("utf-8"))


def main() -> None:
    for rel, texto in paginas().items():
        if R["restrita"](rel):            # vai para o app (com login); no site fica a página curta de acesso restrito
            gravar(R["DESTINO"] / rel, texto)
            R["escrever_stub"](rel.split("/")[0], Path(rel).relative_to(rel.split("/")[0]))
        else:
            gravar(SITE / rel, texto)
        print("ok:", rel)
    gravar(SITE / "sitemap.xml", sitemap((SITE / "sitemap.xml").read_text(encoding="utf-8")))
    print("ok: sitemap.xml")
    # páginas restritas (autor, 21/12/2026): URSS, circularidade, IVAT e novidades só no app, com login
    R["aplicar"]()


if __name__ == "__main__":
    main()
