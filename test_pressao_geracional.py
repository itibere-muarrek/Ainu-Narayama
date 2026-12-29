"""
Testes de src/pressao_geracional.py na tendência mantida (regra do autor, 29/12/2026): população conferida com a home do narayama.live em test_tendencia.py.
Rodar da raiz do repositório:  python test_pressao_geracional.py
"""

from src import pressao_geracional as P

# país: Estruturadores por Ascendente em 2024, 2049, 2074 e 2099, na tendência mantida
RAZAO = {'ITA': ('1.63', '1.02', '0.84', '0.63'), 'KOR': ('2.17', '0.97', '0.51', '0.27'), 'JPN': ('1.46', '1.06', '0.89', '0.60'), 'CRI': ('3.26', '1.72', '0.89', '0.46')}
# país: parte (%) da renda do trabalho do Estruturador que vai aos Ascendentes se o idoso continua a receber o mesmo
CARGA = {'ITA': (29, 46, 55, 74), 'KOR': (11, 25, 48, 88), 'JPN': (22, 30, 36, 54), 'CRI': (15, 28, 54, 104)}
# país: perda (%) do idoso em 2049 e 2074 se os Estruturadores entregam a mesma parte de 2024; perda no consumo
PERDA = {'ITA': ((38, 48), (18, 24)), 'KOR': ((55, 77), (19, 26)), 'JPN': ((27, 39), (10, 14)), 'CRI': ((47, 73), (26, 40))}
# país: aposentado em 2074 (descendente de hoje): mesma parte que ele entregou; só a parte de hoje
DESCENDENTE = {'ITA': (-17, -48), 'KOR': (-48, -77), 'JPN': (-16, -39), 'CRI': (-48, -73)}


def test_razao_e_carga():
    for iso, esperado in RAZAO.items():
        s = P.serie(iso)
        assert tuple(f"{x['e_por_a']:.2f}" for x in s) == esperado, (iso, [x["e_por_a"] for x in s])
        assert tuple(round(x["carga_pct"]) for x in s) == CARGA[iso], (iso, [x["carga_pct"] for x in s])


def test_perda_do_idoso():
    for iso, (saldo, consumo) in PERDA.items():
        s = P.serie(iso)
        assert (round(s[1]["perda_saldo_pct"]), round(s[2]["perda_saldo_pct"])) == saldo, (iso, s)
        assert (round(s[1]["perda_consumo_pct"]), round(s[2]["perda_consumo_pct"])) == consumo, (iso, s)


def test_carga_e_perda_sao_coerentes():
    for iso in P.PAISES:
        s = P.serie(iso)
        for x in s:
            assert abs(x["carga_pct"] * (1 - x["perda_saldo_pct"] / 100) - s[0]["carga_pct"]) < 1e-9, (iso, x)


def test_descendente_de_hoje():
    for iso, (mesma, hoje) in DESCENDENTE.items():
        d = P.descendente(iso)
        assert (round(d["mesma_parte_pct"]), round(d["parte_de_hoje_pct"])) == (mesma, hoje), (iso, d)
        assert d["reposicao_pct"] > d["mesma_parte_pct"], (iso, d)


def test_esquema_fecundidade_um():
    m = P.esquema()
    assert [[round(v) for v in x["coortes"]] for x in m] == [[333, 333, 333], [159, 333, 333], [76, 159, 333], [36, 76, 159], [17, 36, 76]]
    # o total vem das coortes sem arredondar (a soma dos rótulos arredondados do 3º impacto daria 271)
    assert [round(x["total"]) for x in m] == [1000, 825, 568, 270, 129]
    assert [f"{x['asc_por_estr']:.1f}" for x in m] == ["1.0", "1.0", "2.1", "2.1", "2.1"]


def test_publica():
    d = P.publica()
    assert [p["iso"] for p in d["paises"]] == ["ITA", "KOR", "JPN", "CRI"]
    for p in d["paises"]:
        assert len(p["hoje"]) == len(p["reposicao"]) == 4 and p["inicio"] >= 2024
        assert p["tfr"] < P.REPOSICAO


if __name__ == "__main__":
    testes = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in testes:
        t()
        print("ok", t.__name__)
    print(f"{len(testes)} testes passaram")
