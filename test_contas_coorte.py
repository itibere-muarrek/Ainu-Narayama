"""
Testes de src/contas_coorte.py contra as contas conferidas em 05/12/2026.
Rodar da raiz do repositório:  python test_contas_coorte.py
"""

from src import contas_coorte as C

# país: saldo total por pessoa (D, URSS com filhos, sem filhos, A), saldo só com o Estado (idem), casas decimais
SALDOS = {
    "ITA": (("22.0", "-17.9", "-12.3", "11.9"), ("6.9", "-11.1", "-12.2", "13.4"), 1),
    "KOR": (("45.0", "-20.5", "-9.4", "10.0"), ("13.5", "-8.6", "-8.6", "9.3"), 1),
    "JPN": (("2.67", "-2.36", "-1.43", "1.31"), ("1.07", "-1.38", "-1.43", "1.38"), 2),
    "CRI": (("3.60", "-3.22", "-1.08", "1.93"), ("0.89", "-1.08", "-1.08", "2.42"), 2),
}
# país: (base do casal, B em % da renda, entre casais com filhos %, valor de simetria)
CASAL = {"ITA": (14.7, 23.5, 30.0, 11.0), "KOR": (24.0, 31.2, 39.0, 18.0), "JPN": (1.74, 19.1, 26.5, 1.31), "CRI": (2.85, 27.3, 31.7, 2.14)}
# país: parcela (%) no que é posto nos Descendentes: URSS com filhos, adultos sem filhos
POE = {"ITA": (71, 6), "KOR": (93, 4), "JPN": (74, 8), "CRI": (87, 4)}


def _f(v, casas):
    return f"{v:.{casas}f}"


def test_saldos_por_pessoa():
    for iso, (total, estado, casas) in SALDOS.items():
        p = C.por_pessoa(iso)
        assert tuple(_f(p[g]["saldo"], casas) for g in C.POSICOES) == total, (iso, {g: p[g]["saldo"] for g in C.POSICOES})
        assert tuple(_f(p[g]["estado"], casas) for g in C.POSICOES) == estado, (iso, {g: p[g]["estado"] for g in C.POSICOES})


def test_recebido_menos_entregue_fecha_o_saldo():
    for iso in ("ITA", "JPN", "CRI"):
        for g, p in C.por_pessoa(iso).items():
            assert abs(p["recebe"] - p["entrega"] - p["saldo"]) < 1e-3 * max(1.0, abs(p["saldo"])), (iso, g)


def test_casal_e_simetria():
    for iso, (b, pct, com, sim) in CASAL.items():
        c = C.casal(iso)
        casas = 2 if iso in ("JPN", "CRI") else 1
        assert _f(c["base"], casas) == _f(b, casas), (iso, c["base"])
        assert _f(100 * c["base"] / c["renda"], 1) == _f(pct, 1), (iso, c)
        assert _f(100 * c["com_filho"] / c["renda"], 1) == _f(com, 1), (iso, c)
        assert _f(c["simetria"], casas) == _f(sim, casas), (iso, c["simetria"])
        assert c["simetria_min"] < c["simetria"] < c["simetria_max"]


def test_quem_poe_e_restituicao():
    for iso, (com, sem) in POE.items():
        q = C.quem_poe(iso)
        assert abs(sum(q.values()) - 100) < 1e-6
        assert (round(q["U"]), round(q["S"])) == (com, sem), (iso, q)
    assert round(C.restituicao_total("ITA") / 1e9) == 115
    assert round(C.restituicao_total("KOR") / 1e12) == 210
    assert round(C.restituicao_total("JPN") / 1e12) == 31
    assert _f(C.restituicao_total("CRI") / 1e12, 1) == "3.4"


def test_narayama_invertido():
    r = {iso: C.razoes(iso) for iso in C.PAISES}
    assert [_f(r[i]["estado_recebido_a_d"], 1) for i in ("ITA", "JPN", "CRI")] == ["2.8", "2.2", "2.8"]
    assert _f(r["KOR"]["estado_saldo_a_d"], 2) == "0.69"
    assert r["KOR"]["estado_recebido_a_d"] is None and r["KOR"]["recebido_total_a_d"] is None
    assert [_f(r[i]["saldo_negativo_u_s"], 1) for i in C.PAISES] == ["1.5", "2.2", "1.7", "3.0"]
    assert [_f(r[i]["recebido_total_a_d"], 1) for i in ("ITA", "JPN", "CRI")] == ["1.1", "1.0", "0.9"]


# país: (horas por casal, valor das horas, B % renda, simetria por ano, simetria por mês) pela contratação e pelo salário próprio
PRECOS = {
    "ITA": ("580", ("4.318", "23.5", "11.013", "0.918"), ("9.371", "31.6", "14.803", "1.234")),
    "KOR": ("810", ("9.866", "31.2", "18.036", "1.503"), ("18.393", "42.3", "24.431", "2.036")),
    "JPN": ("413", ("0.622", "19.1", "1.305", "0.109"), ("0.764", "20.7", "1.412", "0.118")),
    "CRI": ("400", ("0.720", "27.3", "2.139", "0.178"), ("1.011", "30.0", "2.358", "0.196")),
}


def test_horas_a_dois_precos():
    for iso, (horas, contratacao, proprio) in PRECOS.items():
        g = C.casal_salario_proprio(iso)
        assert f"{g['horas']:.0f}" == horas, (iso, g["horas"])
        for chave, esperado in (("contratacao", contratacao), ("proprio", proprio)):
            x = g[chave]
            obtido = (f"{x['valor']:.3f}", f"{x['pct']:.1f}", f"{x['simetria']:.3f}", f"{x['simetria_mes']:.3f}")
            assert obtido == esperado, (iso, chave, obtido)
        assert g["proprio"]["valor"] >= g["contratacao"]["valor"]
    # pela contratação, os quatro países repetem o valor de simetria da tabela principal
    for iso in C.COM_HORAS:
        assert abs(C.casal_salario_proprio(iso)["contratacao"]["simetria"] - C.casal(iso)["simetria"]) < 1e-6
    assert [C.casal_salario_proprio(i)["origem"] for i in C.PAISES] == ["observadas", "derivadas", "derivadas", "derivadas"]


def test_lacunas_ficam_vazias():
    for iso in ("JPN", "CRI"):
        c = C.casal(iso)
        p = C.por_pessoa(iso)                     # só o cuidado dos filhos; o de idosos fica vazio, não zero
        assert c["horas"] > 0 and c["idosos"] is None and c["sem_idosos"]
        assert p["D"]["sp_rec"] > 0 and p["U"]["sp_da"] > 0
        assert p["A"]["sp_rec"] is None and p["A"]["sp_da"] is None and p["S"]["sp_da"] is None
        t = C.totais(iso)
        assert abs(t["sp_rec"]["D"] - t["sp_da"]["U"]) < 1e-9
    assert 14.9e12 < C.CUIDADO["JPN"]["valor"] < 15.0e12 and 1.12e12 < C.CUIDADO["CRI"]["valor"] < 1.14e12
    k = C.por_pessoa("KOR")
    assert all(k[g]["din"] is None for g in "DUS") and all(k[g]["imp"] is None for g in C.POSICOES)
    assert C.casal("KOR")["hoje"] is None and C.casal("CRI")["hoje"] is None


# país: entregue por adulto aos Descendentes e Ascendentes, dinheiro e impostos, por 100 da renda do trabalho (URSS com filhos, sem filhos)
DE_CADA_100 = {"ITA": (63, 47), "KOR": (41, 24), "JPN": (53, 39), "CRI": (58, 26)}


def test_ficha_publica():
    for iso, esperado in DE_CADA_100.items():
        f = C.ficha_publica(iso)
        assert (round(f["adulto"]["U"]["de_cada_100"]), round(f["adulto"]["S"]["de_cada_100"])) == esperado, (iso, f["adulto"])
        for chave in ("pop_pct", "renda_pct", "consumo_pct"):
            assert abs(sum(v[chave] for v in f["posicoes"].values()) - 100) < 1e-6, (iso, chave)
        x = C.base()["paises"][iso]
        esc = 1e12 if x["escala"] == "trilhoes" else 1e9
        for para, fora in (("D", ("D",)), ("A", ("D", "A"))):    # as setas fecham o que o grupo recebe, fora o que não tem seta
            vindos = sum(v["imposto"] for v in f["fluxos"] if v["para"] == para)
            if iso == "KOR":
                alvo = x["estado_saldo"][para]
            else:
                alvo = x["estado_recebido"][para] * (1 - sum(C.totais(iso)["imp"][g] for g in fora) / sum(x["tributos"].values()))
            assert abs(vindos / esc - alvo) < 1e-6 * abs(alvo), (iso, para)
    ita = C.ficha_publica("ITA")["posicoes"]
    assert [f"{ita[p]['empregos'] / 1e6:.2f}" for p in C.POSICOES] == ["2.12", "4.65", "1.39", "4.28"]
    assert [round(ita[p]["consumo_pct"]) for p in C.POSICOES] == [17, 37, 11, 34]
    for iso in ("JPN", "CRI"):
        fx = {(v["de"], v["para"]): v["horas"] for v in C.ficha_publica(iso)["fluxos"]}
        assert fx["U", "D"] > 0 and fx["S", "D"] == 0
        assert fx["A", "D"] is None and fx["U", "A"] is None and fx["S", "A"] is None


def test_quem_paga_o_consumo_dos_descendentes():
    esperado = {"ITA": (57.7, 34.5, 5.6, 2.3), "JPN": (40.8, 41.6, 17.0, 0.6), "KOR": (51.1, 39.0, 4.7, 5.1), "CRI": (61.4, 26.3, 9.2, 3.1)}
    for iso, v in esperado.items():
        q = C.quem_paga(iso)
        assert tuple(round(x, 1) for x in q) == v, (iso, q)
        assert abs(sum(q) - 100) < 1e-6 and min(q) >= 0
        assert abs(q[0] / 100 - C.parte_familia(iso)) < 1e-12  # mesma parcela usada na ficha da URSS


def test_quem_paga_na_pagina_inicial():
    import json
    import re
    from pathlib import Path

    s = (Path(__file__).resolve().parent / "site_ainu" / "home_base.html").read_text(encoding="utf-8")
    dados = json.loads(re.search(r'<script type="application/json" id="cg-data">(.*?)</script>', s, flags=re.S).group(1))
    assert len(dados["paises"]) == 4
    for p in dados["paises"]:
        assert all(abs(a - b) < 1e-3 for a, b in zip(p["quem_paga"], C.quem_paga(p["iso"]))), p["iso"]
    assert 'id="cg-quem"' in s
    for chave in ("t", "sub", "fam", "est", "yl", "out", "linha", "tabela", "nota"):
        assert len(re.findall(rf"^\s*cg_q_{chave}: ", s, flags=re.M)) == 9, chave


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
