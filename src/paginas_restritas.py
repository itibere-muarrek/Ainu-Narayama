"""
Mostra no app (com login) as páginas restritas do ainu.systems: IVAT, URSS, circularidade e "Todas as novidades" (autor, 21/12/2026).
O HTML é gerado pelos scripts do site e guardado em app/ainu_systems/restritas/ (scripts/site_ainu/restringir.py).
"""
from __future__ import annotations

import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

PASTA = Path(__file__).resolve().parent.parent / "app" / "ainu_systems" / "restritas"


def caminho(pasta: str, lang: str) -> Path:
    en = PASTA / pasta / "en" / "index.html"
    return en if (lang != "pt" and en.exists()) else PASTA / pasta / "index.html"


def mostrar(pasta: str, lang: str, altura: int = 2600) -> None:
    arq = caminho(pasta, lang)
    if not arq.exists():
        st.info("n/d")
        return
    h = arq.read_text(encoding="utf-8")
    rota = arq.parent.relative_to(PASTA).as_posix()
    base = f'<base href="https://ainu.systems/{rota}/" target="_top">'
    h = h.replace("<head>", "<head>\n" + base, 1) if "<head>" in h else re.sub(r"(<head[^>]*>)", r"\1\n" + base, h, count=1)
    # páginas bilíngues num só arquivo (IVAT, novidades): o idioma vem do app
    l = "pt" if lang == "pt" else "en"
    h = h.replace("new URLSearchParams(location.search).get('lang')", f"'{l}'")
    components.html(h, height=altura, scrolling=True)


def baixar(pasta: str, arquivos: dict[str, str]) -> None:
    cols = st.columns(len(arquivos))
    for c, (nome, rotulo) in zip(cols, arquivos.items()):
        arq = PASTA / pasta / nome
        if arq.exists():
            c.download_button(rotulo, arq.read_bytes(), file_name=nome, mime="text/csv")
