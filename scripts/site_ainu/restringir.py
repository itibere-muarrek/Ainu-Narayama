"""
Páginas restritas do ainu.systems (autor, 21/12/2026): IVAT, URSS, circularidade e "Todas as novidades" só abrem com login e
senha, dentro do app (ainu-systems.onrender.com, src/auth.py). A página inicial pode citá-las no bloco de atualização, mas os
links levam ao app.

O que este passo faz, sempre depois dos geradores (montar_site.py, gerar_pagina_ivat.py, atualizar_novidades.py o chamam no fim):
  1. move cada página gerada em landing/ainu-systems/<pasta>/ para app/ainu_systems/restritas/<pasta>/ (com os CSV da pasta);
  2. deixa no lugar uma página curta de acesso restrito (noindex) com o link para a página do app;
  3. troca, em todas as páginas públicas do ainu.systems, os links para essas pastas pelos endereços do app;
  4. tira essas pastas do sitemap.xml.

Rodar da raiz do repositório:  python scripts/site_ainu/restringir.py
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SITE = RAIZ / "landing" / "ainu-systems"
DESTINO = RAIZ / "app" / "ainu_systems" / "restritas"
APP = "https://ainu-systems.onrender.com"
# pasta do site -> página do app (nome do arquivo em app/ainu_systems/pages/, sem número)
RESTRITAS = {"ivat": "IVAT", "urss": "URSS", "circularidade": "Circularidade", "novidades": "Novidades", "perfis-nta": "Perfis_NTA"}
MARCA = "<!-- AINU-RESTRITA -->"

STUB = """<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>{titulo} | AINU.Systems</title>
<link rel="icon" type="image/png" href="{raiz}Ainu.png">
<style>
body {{ margin:0; font-family:Inter, system-ui, sans-serif; color:#0D1B2A; background:#F7F9FB; }}
main {{ max-width:640px; margin:12vh auto; padding:0 1.2rem; }}
a.logo {{ font-family:'JetBrains Mono', monospace; letter-spacing:.14em; font-size:.8rem; color:#1B6CA8; text-decoration:none; }}
h1 {{ font-size:1.6rem; margin:.8rem 0; }}
p {{ color:#3D5166; line-height:1.6; }}
a.botao {{ display:inline-block; margin:.6rem .6rem 0 0; padding:.55rem 1rem; border:1px solid #1B6CA8; border-radius:6px; color:#1B6CA8; text-decoration:none; }}
</style>
</head>
<body>
{marca}
<main>
<a class="logo" href="{raiz}">AINU.SYSTEMS</a>
<h1>{titulo}</h1>
<p>Página para colaboradores: acesso com login e senha.<br>Page for collaborators: access with login and password.</p>
<a class="botao" href="{app}/{pagina}?lang=pt">Entrar (PT)</a><a class="botao" href="{app}/{pagina}?lang=en">Sign in (EN)</a>
</main>
</body>
</html>
"""
TITULO = {"ivat": "IVAT", "urss": "URSS", "circularidade": "Circularidade", "novidades": "Novidades / Updates", "perfis-nta": "Perfis NTA / NTA profiles"}


def mover() -> list[str]:
    feitos = []
    for pasta in RESTRITAS:
        origem = SITE / pasta
        if not origem.exists():
            continue
        for arq in sorted(origem.rglob("*")):
            if arq.is_dir():
                continue
            rel = arq.relative_to(origem)
            if arq.suffix == ".html" and MARCA in arq.read_text(encoding="utf-8", errors="ignore"):
                continue                                   # já é a página curta
            alvo = DESTINO / pasta / rel
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(arq), alvo)
            feitos.append(f"{pasta}/{rel.as_posix()}")
        for sub in sorted([p for p in origem.rglob("*") if p.is_dir()], key=lambda p: -len(p.parts)):
            if not any(sub.iterdir()):
                sub.rmdir()
        for idx in [Path("index.html")] + ([Path("en/index.html")] if (DESTINO / pasta / "en" / "index.html").exists() else []):
            escrever_stub(pasta, idx)
    return feitos


def stub(pasta: str, idx: Path) -> str:
    return STUB.format(titulo=TITULO[pasta], raiz="../" * len(idx.parts), marca=MARCA, app=APP, pagina=RESTRITAS[pasta])


def escrever_stub(pasta: str, idx: Path) -> None:
    (SITE / pasta / idx).parent.mkdir(parents=True, exist_ok=True)
    (SITE / pasta / idx).write_text(stub(pasta, idx), encoding="utf-8")


def restrita(rel: str) -> bool:
    """rel: caminho relativo a landing/ainu-systems/ (ex.: 'urss/en/index.html')."""
    return rel.split("/")[0] in RESTRITAS


_LINK = re.compile(r'(href=\\?["\'])(?:https://ainu\.systems/|(?:\.\./)*)(' + "|".join(RESTRITAS) + r')/(en/)?(?:index\.html)?(?:\?lang=(\w+))?')


def reescrever(h: str) -> str:
    def troca(m):
        lang = m.group(4) or ("en" if m.group(3) else "pt")
        return f'{m.group(1)}{APP}/{RESTRITAS[m.group(2)]}?lang={lang}'
    return _LINK.sub(troca, h)


def links() -> int:
    n = 0
    for arq in list(SITE.rglob("*.html")) + list(DESTINO.rglob("*.html")):
        if arq.is_relative_to(SITE) and any(arq.is_relative_to(SITE / p) for p in RESTRITAS):
            continue
        h = arq.read_bytes().decode("utf-8")
        novo = reescrever(h)
        if novo != h:
            arq.write_bytes(novo.encode("utf-8"))
            n += 1
    return n


def sitemap() -> None:
    arq = SITE / "sitemap.xml"
    x = arq.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in x else "\n"
    pad = r"[ \t]*<url>\s*<loc>https://ainu\.systems/(?:" + "|".join(RESTRITAS) + r")/[^<]*</loc>.*?</url>[ \t]*\r?\n"
    novo = re.sub(pad, "", x, flags=re.S)
    if novo != x:
        arq.write_bytes(novo.encode("utf-8"))


def aplicar() -> None:
    feitos = mover()
    n = links()
    sitemap()
    print(f"ok: restritas ({len(feitos)} arquivos movidos para {DESTINO.relative_to(RAIZ)}; links trocados em {n} páginas públicas)")


if __name__ == "__main__":
    aplicar()
