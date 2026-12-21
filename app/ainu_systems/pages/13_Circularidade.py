"""
ainu.systems — Circularidade (página restrita: só com login; autor, 21/12/2026).
O conteúdo é a página gerada pelos scripts do site, guardada em app/ainu_systems/restritas/circularidade/ (scripts/site_ainu/restringir.py).
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))

from src import paginas_restritas as P
from src.auth import exigir_login
from src.i18n import seletor_idioma
from src.i18n_simulacao import ts

st.set_page_config(page_title="ainu.systems — Circularidade", layout="wide")
lang = seletor_idioma()
exigir_login(lambda k: ts(k, lang))

P.mostrar("circularidade", lang)
