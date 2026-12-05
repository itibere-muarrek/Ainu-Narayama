"""
Testes de src/contas_coorte.py contra as contas conferidas em 05/12/2026.
Rodar da raiz do repositório:  python test_contas_coorte.py
"""

from src import contas_coorte as C

# país: saldo total por pessoa (D, URSS com filhos, sem filhos, A), saldo só com o Estado (idem), casas decimais
SALDOS = {
    "ITA": (("22.0", "-17.9", "-12.3", "11.9"), ("6.9", "-11.1", "-12.2", "13.4"), 1),
    "KOR": (("45.0", "-20.5", "-9.4", "10.0"), ("13.5", "-8.6", "-8.6", "9.3"), 1),
    "JPN": (("2.12", "-2.01", "-1.43", "1.31"), ("1.07", "-1.38", "-1.43", "1.38"), 2),
    "CRI": (("2.96", "-2.68", "-1.08", "1.93"), ("0.89", "-1.08", "-1.08", "2.42"), 2),
}
# país: (base do casal, B em % da renda, entre casais com filhos %, valor de simetria)
CASAL = {"ITA": (14.7, 23.5, 30.0, 11.0), "KOR": (24.0, 31.2, 39.0, 18.0), "JPN": (1.12, 12.3, 17.1, 0.84), "CRI": (2.13, 20.4, 23.7, 1.60)}
# país: parcela (%) no que é posto nos Descendentes: URSS com filhos, adultos sem filhos
POE = {"ITA": (71, 6), "KOR": (93, 4), "JPN": (68, 10), "CRI": (84, 4)}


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
    assert round(C.restituicao_total("JPN") / 1e12) == 20
    assert _f(C.restituicao_total("CRI") / 1e12, 1) == "2.5"


def test_narayama_invertido():
    r = {iso: C.razoes(iso) for iso in C.PAISES}
    assert [_f(r[i]["estado_recebido_a_d"], 1) for i in ("ITA", "JPN", "CRI")] == ["2.8", "2.2", "2.8"]
    assert _f(r["KOR"]["estado_saldo_a_d"], 2) == "0.69"
    assert r["KOR"]["estado_recebido_a_d"] is None and r["KOR"]["recebido_total_a_d"] is None
    assert [_f(r[i]["saldo_negativo_u_s"], 1) for i in C.PAISES] == ["1.5", "2.2", "1.4", "2.5"]


def test_lacunas_ficam_vazias():
    for iso in ("JPN", "CRI"):
        c = C.casal(iso)
        assert c["horas"] is None and c["idosos"] is None and c["so_dinheiro"]
        assert all(p["sp_rec"] is None and p["sp_da"] is None for p in C.por_pessoa(iso).values())
    k = C.por_pessoa("KOR")
    assert all(k[g]["din"] is None for g in "DUS") and all(k[g]["imp"] is None for g in C.POSICOES)
    assert C.casal("KOR")["hoje"] is None and C.casal("CRI")["hoje"] is None


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
