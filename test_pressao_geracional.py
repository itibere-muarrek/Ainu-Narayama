"""
Testes de src/pressao_geracional.py contra as contas conferidas em 05/12/2026.
Rodar da raiz do repositório:  python test_pressao_geracional.py
"""

from src import pressao_geracional as P

# país: Estruturadores por Ascendente em 2024, 2049, 2074 e 2099, com a TFR de hoje
RAZAO = {"ITA": ("1.63", "0.99", "0.93", "0.84"), "KOR": ("2.17", "0.95", "0.59", "0.51"),
         "JPN": ("1.46", "1.03", "0.99", "0.91"), "CRI": ("3.26", "1.62", "0.93", "0.79")}
# país: parte (%) da renda do trabalho do Estruturador que vai aos Ascendentes se o idoso continua a receber o mesmo
CARGA = {"ITA": (29, 47, 50, 55), "KOR": (11, 25, 41, 47), "JPN": (22, 31, 33, 36), "CRI": (15, 29, 52, 61)}
# país: perda (%) do idoso em 2049 e 2074 se os Estruturadores entregam a mesma parte de 2024; perda no consumo
PERDA = {"ITA": ((39, 43), (19, 21)), "KOR": ((56, 73), (19, 25)), "JPN": ((29, 32), (11, 12)), "CRI": ((50, 72), (27, 39))}
# país: aposentado em 2074 (descendente de hoje): mesma parte que ele entregou; só a parte de hoje
DESCENDENTE = {"ITA": (-7, -43), "KOR": (-38, -73), "JPN": (-4, -32), "CRI": (-43, -72)}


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
        assert len(p["hoje"]) == len(p["reposicao"]) == len(p["sem_migracao"]) == 4
        assert p["tfr"] < P.REPOSICAO


if __name__ == "__main__":
    testes = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in testes:
        t()
        print("ok", t.__name__)
    print(f"{len(testes)} testes passaram")
