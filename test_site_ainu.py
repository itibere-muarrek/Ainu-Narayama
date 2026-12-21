"""
Testes das páginas do ainu.systems montadas por scripts/site_ainu/montar_site.py (20/12/2026).
Rodar da raiz do repositório:  python test_site_ainu.py
"""
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts" / "site_ainu"))
import montar_site as m  # noqa: E402

PAGINAS = m.paginas()


def test_site_atualizado():
    """O que está em landing/ é o que a fonte produz."""
    for rel, texto in PAGINAS.items():
        destino = m.R["DESTINO"] if m.R["restrita"](rel) else m.SITE   # páginas restritas ficam no app (21/12/2026)
        assert (destino / rel).read_text(encoding="utf-8") == texto, f"{rel} desatualizado: rode scripts/site_ainu/montar_site.py"


def test_restritas():
    """URSS, circularidade, IVAT e novidades: no site só a página curta; nenhum link público aponta para elas."""
    for pasta in m.R["RESTRITAS"]:
        assert m.R["MARCA"] in (m.SITE / pasta / "index.html").read_text(encoding="utf-8"), pasta
        assert (m.R["DESTINO"] / pasta / "index.html").is_file(), pasta
    for rel, texto in PAGINAS.items():
        if not m.R["restrita"](rel):
            assert not re.search(r'href=\\?["\'](?:\.\./)*(?:' + "|".join(m.R["RESTRITAS"]) + r')/', texto), rel


def test_links_locais():
    n = 0
    for rel, texto in PAGINAS.items():
        if m.R["restrita"](rel):
            continue
        pasta = (m.SITE / rel).parent
        for h in set(re.findall(r'(?:href|src)=\\?["\']([^"\'\\]+)', texto)):
            if re.match(r"(https?:|mailto:|data:|//|\$|' )", h):
                continue
            u = urlsplit(h)
            alvo = (pasta / u.path).resolve() if u.path else (m.SITE / rel)
            alvo = alvo / "index.html" if alvo.is_dir() else alvo
            assert alvo.is_file(), (rel, h)
            if u.fragment:
                assert f'id="{u.fragment}"' in alvo.read_text(encoding="utf-8"), (rel, h)
            n += 1
    assert n > 60, n


def test_textos_nos_nove_idiomas():
    home = PAGINAS["index.html"]
    for chave in set(re.findall(r'data-i18n="(\w+)"', home)):
        padrao = rf'"{chave}": "' if chave.startswith("nv_") else rf"^\s*{chave}:"
        assert len(re.findall(padrao, home, flags=re.M)) == 9, chave


def test_ingles_sem_portugues():
    for rel, texto in PAGINAS.items():
        if "/en/" in rel:
            corpo = re.sub(r"<(style|script)[^>]*>.*?</\1>|<[^>]+>", " ", texto, flags=re.S)
            resto = re.findall(r"\b(?:não|são|países|geração|gerações|filhos|retorno|solo|quem|como|dos|das)\b", corpo)
            assert not resto, (rel, resto)


def test_sitemap():
    x = (m.SITE / "sitemap.xml").read_text(encoding="utf-8")
    assert m.sitemap(x) == x
    for loc in re.findall(r"<loc>https://ainu\.systems/(.*?)</loc>", x):
        assert (m.SITE / loc / "index.html").is_file(), loc


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
