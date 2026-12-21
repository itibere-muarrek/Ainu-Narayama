"""
ainu.systems — Perfis NTA por idade (página restrita: só com login; autor, 21/12/2026).
O conteúdo é a página gerada por scripts/gerar_perfis_nta.py, guardada em app/ainu_systems/restritas/perfis-nta/ (scripts/site_ainu/restringir.py).
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))

from src import paginas_restritas as P
from src.auth import exigir_login
from src.i18n import seletor_idioma
from src.i18n_simulacao import ts

st.set_page_config(page_title="ainu.systems — Perfis NTA", layout="wide")
lang = seletor_idioma()
exigir_login(lambda k: ts(k, lang))

pasta = P.PASTA / "perfis-nta"
pdf = f"perfis-nta-apresentacao-{'pt' if lang == 'pt' else 'en'}.pdf"
c1, c2 = st.columns(2)
if (pasta / pdf).exists():
    c1.download_button("Apresentação (PDF)" if lang == "pt" else "Presentation (PDF)", (pasta / pdf).read_bytes(), file_name=pdf, mime="application/pdf")
if (pasta / "perfis_nta_derivados.json").exists():
    c2.download_button("Valores derivados (JSON)" if lang == "pt" else "Derived values (JSON)", (pasta / "perfis_nta_derivados.json").read_bytes(),
                       file_name="perfis_nta_derivados.json", mime="application/json")
P.mostrar("perfis-nta", lang, altura=3200)
