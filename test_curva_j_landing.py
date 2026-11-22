"""
Testes da Curva em J (Paper 3) no painel "Contas Nacionais por Nascimentos" da landing ainu.systems
(scripts/gerar_curva_j_landing.py), 2026-11-22.
Rodar da raiz do repositório:  python test_curva_j_landing.py
"""

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts"))

import gerar_curva_j_landing as g
from src.emprego_paper3 import PARAMETROS, curva_j

PAGINA = g.PAGINA


def _html() -> str:
    return PAGINA.read_text(encoding="utf-8")


def _json_da_pagina() -> dict:
    m = re.search(r'<script type="application/json" id="cj-data">(.*?)</script>', _html(), flags=re.S)
    assert m, "JSON da curva em J não encontrado na landing"
    return json.loads(m.group(1))


def test_curvas_na_pagina_batem_com_o_motor_emprego_paper3():
    d = _json_da_pagina()
    assert [p["iso"] for p in d["paises"]] == g.PAISES
    for p in d["paises"]:
        iso = p["iso"]
        baixa = curva_j(iso, retorno=0.0)
        alta = curva_j(iso, retorno=PARAMETROS[iso]["retorno_demanda"])
        assert p["baixa"] == [round(float(v), 2) for v in baixa.pct], f"{iso}: curva sem retorno desatualizada"
        assert p["alta"] == [round(float(v), 2) for v in alta.pct], f"{iso}: curva com retorno desatualizada"
        assert p["fundoAnoBaixa"] == baixa.ano_fundo and p["fundoAnoAlta"] == alta.ano_fundo
        assert p["cruzaBaixa"] == baixa.ano_cruza and p["cruzaAlta"] == alta.ano_cruza


def test_dominio_fixo_cobre_as_3_curvas():
    d = _json_da_pagina()
    for p in d["paises"]:
        assert all(d["yMin"] <= v <= d["yMax"] for v in p["baixa"] + p["alta"]), f"{p['iso']} fora do domínio fixo do eixo Y"
    assert d["anoMin"] == 2024 and d["anoMax"] == 2100
    assert d["xTicks"][0] == d["anoMin"] and d["xTicks"][-1] == d["anoMax"] - 1  # 2024, 2049, 2074, 2099


def test_cenario_com_retorno_e_sempre_menos_negativo_e_fundo_mais_cedo():
    # "com retorno da demanda" é um teto que amortece o custo: nunca deveria piorar o cenário sem retorno
    d = _json_da_pagina()
    for p in d["paises"]:
        assert all(a >= b - 1e-6 for a, b in zip(p["alta"], p["baixa"])), f"{p['iso']}: cenário com retorno ficou pior que sem retorno em algum ano"
        assert p["fundoPctAlta"] > p["fundoPctBaixa"]
        assert p["fundoAnoAlta"] <= p["fundoAnoBaixa"]
        assert p["cruzaAlta"] <= p["cruzaBaixa"]


def test_textos_em_9_idiomas_com_placeholders_consistentes():
    html = _html()
    for lang in g.IDIOMAS:
        trecho = re.search(rf"^  {lang}: \{{\n(.*?)^  \}},?\n", html, flags=re.S | re.M)
        assert trecho, f"bloco do idioma {lang} não encontrado"
        for chave in g.TEXTOS[lang]:
            assert f"{chave}: " in trecho.group(1), f"{lang}: falta a chave {chave}"
        assert "{fundo}" in g.TEXTOS[lang]["cj_stat_low"] and "{ano}" in g.TEXTOS[lang]["cj_stat_low"] and "{cruza}" in g.TEXTOS[lang]["cj_stat_low"]
        assert "{retorno}" in g.TEXTOS[lang]["cj_stat_high"]


def test_renderizador_e_marcadores_no_html():
    html = _html()
    for trecho in ("function renderCurvaJ(lang)", "renderCurvaJ(lang);", 'id="cj-svg"', 'id="cj-tabs"', 'id="panel-nta"'):
        assert trecho in html, f"falta no index.html: {trecho}"


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
