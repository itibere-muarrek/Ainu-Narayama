"""
Testes do ranking do N*_Obs e do quadro "N* em 30 segundos" no topo da landing ainu.systems
(scripts/gerar_ranking_landing.py), 2026-11-22.
Rodar da raiz do repositório:  python test_ranking_landing.py
"""

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts"))

import gerar_ranking_landing as g
from src.config import PAISES_REINO_UNIDO
from src.registro_n import calculo

PAGINA = g.PAGINA


def _html() -> str:
    return PAGINA.read_text(encoding="utf-8")


def _json_da_pagina() -> dict:
    m = re.search(r'<script type="application/json" id="rank-data">(.*?)</script>', _html(), flags=re.S)
    assert m, "JSON do ranking não encontrado na landing"
    return json.loads(m.group(1))


def test_ranking_na_pagina_bate_com_o_registro_dos_33_paises():
    d = _json_da_pagina()
    csv_n = {r.codigo: round(float(r.n_estrela), 4) for r in calculo().itertuples()}
    assert len(d["paises"]) == 33 == len(csv_n)
    assert all(set(p["nomes"]) == set(g.IDIOMAS) and all(x.endswith("*") for x in p["nomes"].values()) for p in d["paises"] if p["iso"] in PAISES_REINO_UNIDO)
    assert {p["iso"]: p["n"] for p in d["paises"]} == csv_n, "a landing está desatualizada: rode scripts/gerar_ranking_landing.py"
    assert [p["n"] for p in d["paises"]] == sorted((p["n"] for p in d["paises"]), reverse=True), "ranking fora de ordem"


def test_limiares_e_destaques():
    d = _json_da_pagina()
    assert d["limiares"] == [0.71, 0.9, 1.4, 2.0]  # os mesmos do glossário (PEC < 0,71 ... PEEC >= 2,00)
    assert {p["iso"] for p in d["paises"] if p.get("p3")} == {"ITA", "KOR", "CRI"}  # países do Paper 3
    assert all(0 < p["n"] < d["max"] for p in d["paises"])


def test_zonas_do_json_seguem_a_classificacao_provisoria_do_csv():
    d = _json_da_pagina()
    zonas = {r.codigo: g.codigo_zona(r.status) for r in calculo().itertuples()}
    assert {p["iso"]: p["z"] for p in d["paises"]} == zonas


def test_textos_em_9_idiomas_e_aviso_de_zonas_provisorias():
    html = _html()
    for lang in g.IDIOMAS:
        trecho = re.search(rf"^  {lang}: \{{\n(.*?)^  \}},?\n", html, flags=re.S | re.M)
        assert trecho, f"bloco do idioma {lang} não encontrado"
        for chave in g.TEXTOS[lang]:
            assert f"{chave}: " in trecho.group(1), f"{lang}: falta a chave {chave}"
    # o aviso de limites aparece em todos os idiomas (F4 e "não é previsão")
    for lang in g.IDIOMAS:
        assert "F4" in g.TEXTOS[lang]["thirty_3"], f"{lang}: o aviso de zonas provisórias sumiu"


def test_renderizador_e_marcadores_no_html():
    html = _html()
    for trecho in ("function renderRank(lang)", "renderRank(lang);", 'id="rank-plot"', 'class="hero-head"', "<!-- NOV-ANCHOR -->"):
        assert trecho in html, f"falta no index.html: {trecho}"


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
