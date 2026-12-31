"""
Testes do mapa-múndi da Tabela Geracional (narayama.live/tabela-geracional/), layout de 27/12/2026
(scripts/narayama_live/gerar_tabela_geracional.py). Rodar da raiz do repositório:
    python test_tabela_geracional_mundo.py
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts" / "narayama_live"))

import gerar_tabela_geracional as g  # noqa: E402
from src.config import PAISES_SITES  # noqa: E402
from src.registro_n import carregar  # noqa: E402

TODOS_33 = set(PAISES_SITES)


def _html() -> str:
    return g.PAGINA.read_text(encoding="utf-8")


def test_todos_os_33_do_ainu_aparecem_uma_vez_no_mapa():
    isos_mapa = {iso for iso, _, _ in g.WORLD_TILES}
    assert TODOS_33 <= isos_mapa, "algum dos 33 países do AINU não está no mapa-múndi"


def test_sem_posicao_duplicada_no_mapa():
    posicoes = [(row, col) for _, row, col in g.WORLD_TILES]
    assert len(posicoes) == len(set(posicoes)), "duas entradas do mapa-múndi na mesma célula (linha, coluna)"
    isos = [iso for iso, _, _ in g.WORLD_TILES]
    assert len(isos) == len(set(isos)), "sigla repetida em WORLD_TILES"


def test_series_sem_sobreposicao_com_o_mapa_principal():
    principais = {iso for iso, _, _ in g.WORLD_TILES}
    extras = set(g.SERIES_1) | set(g.SERIES_2)
    assert not (principais & extras), "país nas séries e no mapa principal ao mesmo tempo"
    assert len(g.SERIES_1) == len(set(g.SERIES_1)) and len(g.SERIES_2) == len(set(g.SERIES_2))


def test_mapa_na_pagina_traz_os_33_paises_com_n_e_farol_do_registro():
    html = _html()
    reg = {p["iso"]: p for p in carregar()["paises"]}
    assert set(reg) == TODOS_33
    bloco = re.search(r'<nav>.*?(<div class="wleg-row">.*?)<p><a href="/paises/"', html, flags=re.S)
    assert bloco, "bloco do mapa-múndi não encontrado na página em português"
    trecho = bloco.group(1)
    for iso in TODOS_33:
        r = reg[iso]
        n_fmt = g.n(r["n_estrela"], 2, "pt")
        assert f">{n_fmt}" in trecho, f"{iso}: N* ({n_fmt}) não aparece no mapa"
        farol_txt = f"({r['farol']})" if r["farol"] else "(s/d)"
        assert farol_txt in trecho, f"{iso}: farol {farol_txt} não aparece no mapa"


def test_tiles_inativos_tem_sigla_e_aviso_sem_dado():
    html = _html()
    inativos_amostra = ["BEL", "GRC", "PAK", "KEN", "CUB"]  # fora dos 33 países do AINU
    for iso in inativos_amostra:
        assert iso not in TODOS_33
        assert re.search(rf'title="{iso} — [^"]*">{iso}</div>', html), f"{iso}: tile inativo não encontrado como esperado"


def test_textos_em_9_idiomas():
    html = _html()
    for lang in g.IDIOMAS:
        assert f'<option value="{lang}">' in html, f"idioma {lang} fora do seletor"
    assert "sem dado ainda" in html and "no data yet" in html


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
