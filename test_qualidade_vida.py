"""
Testes de src/qualidade_vida.py: coerência interna dos valores copiados das fontes e das contas feitas sobre eles.
Rodar da raiz do repositório:  python test_qualidade_vida.py
"""

from src import qualidade_vida as Q


def test_italia():
    assert [Q.italia(c)["aperto"] for c in ("A2_2LT65", "A2_DCH_GE3", "A1_DCH", "A1_GE65", "DCH", "NDCH")] == [45.0, 72.2, 67.3, 57.9, 60.1, 50.6]
    assert Q.italia("A2_2LT65")["renda_vs_referencia"] == 0
    assert round(Q.italia("A2_DCH_GE3")["renda_vs_referencia"]) == -41
    assert Q.italia("A1_LT65")["renda"] is None and Q.italia("A1_GE65")["renda_vs_referencia"] is None
    assert Q.italia("TOTAL")["superlotacao"] is None
    assert sorted(c for g in Q.GRUPOS_ITALIA.values() for c in g) == sorted(Q.ITALIA)


def test_japao_composicao_fecha_a_renda():
    for g in Q.GRUPOS_JAPAO:
        d = Q.japao(g)
        soma = d["trabalho"] + d["pensoes"] + d["patrimonio"] + d["beneficios"] + d["outros"]
        assert abs(soma - d["renda"]) <= 0.25, (g, soma, d["renda"])          # a fonte arredonda cada parcela
        assert d["auxilio_crianca"] <= d["beneficios"]
    assert Q.japao("idosos")["publico"] == 201.8 and Q.japao("criancas")["publico"] == 41.1
    assert f"{Q.razao_dinheiro_publico():.1f}" == "4.9"
    assert Q.japao("nao_idosos")["vida_dificil"] is None


def test_ocde():
    assert Q.SUPERLOTACAO["JPN"] is None
    for iso in ("ITA", "KOR", "CRI", "OCDE"):
        _, menor, adulto, idoso = Q.SUPERLOTACAO[iso]
        assert menor > adulto > idoso, iso
    # criança mais pobre que a população total na Itália, Costa Rica e média da OCDE; menos no Japão e na Coreia
    assert [iso for iso in Q.POBREZA if Q.POBREZA[iso][1] > Q.POBREZA[iso][2]] == ["ITA", "CRI", "OCDE"]


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
