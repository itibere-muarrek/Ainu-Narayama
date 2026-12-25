"""
Testes de src/ficha_urss.py contra os valores da ficha aprovada (05/12/2026); Itália com o perfil de 2023 desde 25/12/2026 (ordem do autor).
Rodar da raiz do repositório:  python test_ficha_urss.py
"""

from src import ficha_urss as U

# país: (empregos por adulto, empregos por 1, 2 e 3 filhos, anos de trabalho adulto para 1, 2 e 3 filhos)
APROVADO = {
    "ITA": ("0.21", ("0.19", "0.37", "0.56"), ("15.7", "31.4", "47.2")),
    "JPN": ("0.28", ("0.26", "0.53", "0.79"), ("12.7", "25.3", "38.0")),
    "KOR": ("0.25", ("0.31", "0.63", "0.94"), ("20.0", "40.0", "60.0")),
    "CRI": ("0.25", ("0.20", "0.40", "0.61"), ("14.6", "29.2", "43.9")),
}


def test_valores_aprovados():
    for iso, (adulto, filhos, anos) in APROVADO.items():
        f = U.ficha(iso)
        assert f"{f['empregos_adulto']:.2f}" == adulto, (iso, f["empregos_adulto"])
        assert tuple(f"{v:.2f}" for v in f["empregos_filhos"]) == filhos, (iso, f["empregos_filhos"])
        assert tuple(f"{v:.1f}" for v in f["anos_trabalho"]) == anos, (iso, f["anos_trabalho"])


def test_lacunas_ficam_vazias():
    for iso in ("JPN", "KOR", "CRI"):
        assert U.ficha(iso)["gasto"] is None and U.ficha(iso)["tempo_dupla"] is None
    assert U.ficha("CRI")["tempo_filhos"] is None


# país: (avulso, investido por filho, fica com 3 filhos, parte com 1 filho) na unidade do perfil NTA.
# Recalculado em 08/12/2026 com a parte da família medida (antes: 48% e a faixa simulada de 48% a 61,4%).
CONTAS = {
    "ITA": (30444, (11606, 11606), (26070, 26070), (19, 19)),
    "JPN": (4397779, (1057582, 1057582), (5622814, 5622814), (12, 12)),
    "KOR": (39305, (17243, 17243), (26880, 26880), (22, 22)),
    "CRI": (5077, (2175, 2175), (3629, 3629), (21, 21)),
}
# país: (renda, consumo, déficit do idoso, % coberta, déficit / renda de um adulto)
IDOSO = {
    "ITA": (3496, 27438, 23943, "12.7", "0.79"),
    "JPN": (498014, 3798703, 3300689, "13.1", "0.75"),
    "KOR": (7487, 26545, 19058, "28.2", "0.48"),
    "CRI": (668, 4429, 3761, "15.1", "0.74"),
}


def test_contas_das_unidades():
    for iso, (avulso, filho, fica3, parte1) in CONTAS.items():
        c, f = U.contas_unidades(iso), U.MOEDA[iso][1]
        assert round(c["avulso"] / f) == avulso and abs(c["dupla"] - 2 * c["avulso"]) < 1e-6, iso
        assert tuple(round(v / f) for v in c["por_filho"]) == filho, (iso, c["por_filho"])
        assert tuple(round(v / f) for v in c["filhos"][2]["fica"]) == fica3, (iso, c["filhos"][2]["fica"])
        assert tuple(round(v) for v in c["filhos"][0]["parte"]) == parte1, (iso, c["filhos"][0]["parte"])
        for x in c["filhos"]:                                         # o que fica mais o que vai aos filhos fecha a renda da dupla
            assert abs(x["fica"][0] + x["investe"][1] - c["dupla"]) < 1e-6
            assert abs(x["fica"][1] + x["investe"][0] - c["dupla"]) < 1e-6


def test_parte_da_familia_medida():
    from src.contas_coorte import parte_familia

    for iso, esperado in (("ITA", "57.7"), ("JPN", "40.8"), ("KOR", "51.1"), ("CRI", "61.4")):
        assert f"{100 * parte_familia(iso):.1f}" == esperado, (iso, parte_familia(iso))


def test_idoso_avulso():
    for iso, (renda, consumo, deficit, coberto, razao) in IDOSO.items():
        a, f = U.idoso_avulso(iso), U.MOEDA[iso][1]
        assert (round(a["renda"] / f), round(a["consumo"] / f), round(a["deficit"] / f)) == (renda, consumo, deficit), (iso, a)
        assert f"{a['coberto']:.1f}" == coberto and f"{a['deficit_por_renda_adulto']:.2f}" == razao, (iso, a)


def test_lacunas_das_contas():
    assert U.idoso_avulso("ITA")["vivem_sos"] is None
    assert U.contas_unidades("CRI")["horas_valor"] is None and U.contas_unidades("CRI")["observado_mes"] is None
    assert round(U.contas_unidades("ITA")["horas_valor"]) == 5938      # (213 + 584) h x 7,45


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
