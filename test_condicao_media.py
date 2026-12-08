"""
Testes de src/condicao_media.py e da inclusão de Costa Rica e Paraguai (2026-11-10).
Rodar da raiz do repositório:  python test_condicao_media.py
"""

import pandas as pd

from src.condicao_media import ANOS_CICLO, resumo_2099, tabela_condicao
from src.config import DATA_PROCESSED_DIR, PAISES


def test_cri_pry_no_cadastro_e_no_n_index():
    assert {"CRI", "PRY"} <= set(PAISES) and len(PAISES) == 30
    n = pd.read_csv(DATA_PROCESSED_DIR / "n_index_2024.csv").set_index("codigo")
    assert len(n) == 30
    assert abs(n.loc["CRI", "n_estrela"] - 1.3229) < 1e-3 and abs(n.loc["PRY", "n_estrela"] - 2.4001) < 1e-3
    assert pd.isna(n.loc["CRI", "n_estrela_mig"])  # sem ajustes de cenário: não inventados


def test_28_paises_originais_nao_mudaram():
    n = pd.read_csv(DATA_PROCESSED_DIR / "n_index_2024.csv").set_index("codigo")
    assert abs(n.loc["ITA", "n_estrela"] - 0.608) < 1e-3 and abs(n.loc["KOR", "n_estrela"] - 0.4842) < 1e-3  # KOR: C80/D20 -> C50/D50 -> C30/D70 em 2026-11-11 (0,456 antes; C50/D50 e C30/D70 têm os mesmos cortes 22/61)


def test_tabela_condicao_formato_e_valores_conhecidos():
    df = tabela_condicao(["ITA", "KOR"])
    assert set(df.ano) == set(ANOS_CICLO) and set(df.cenario) == {"tendencia", "meta"}
    assert len(df) == 2 * 2 * len(ANOS_CICLO)
    r = resumo_2099(df).set_index("pais")
    # valores da exploração de 2026-11-10 (TFT -> 2,1 em 25 anos, mantida)
    assert abs(r.loc["ITA", "n_2099_meta"] - 1.01) < 0.01 and abs(r.loc["ITA", "a_e_2099_meta"] - 0.72) < 0.01
    assert abs(r.loc["KOR", "a_e_2099_tendencia"] - 1.40) < 0.01
    # a Meta não piora a razão Ascendentes/Estruturador em 2099 nesses países de TFT baixa
    assert (r["a_e_2099_meta"] < r["a_e_2099_tendencia"]).all()
    # 2024 é igual nos dois cenários (a rampa começa depois)
    d24 = df[df.ano == 2024].pivot_table(index="pais", columns="cenario", values="A_E")
    assert (d24["tendencia"] - d24["meta"]).abs().max() < 1e-9


def test_traducoes_da_pagina_completas():
    """Os 9 idiomas têm todas as chaves; o asterisco do N* segue escapado; a nota de tradução só falta em PT."""
    from src.i18n import IDIOMAS
    from src.i18n_condicao import TX, tcm

    for chave, entrada in TX.items():
        faltam = [lg for lg in IDIOMAS if lg not in entrada]
        assert not faltam, f"{chave}: sem {faltam}"
    for lg in IDIOMAS:
        for chave in ("cm_aviso", "cm_graf_n"):
            texto = tcm(chave, lg)
            assert "N*" not in texto.replace("N\\*", ""), f"{chave}/{lg}: asterisco do N* sem escape"
        assert (tcm("cm_nota_idioma", lg) == "") == (lg == "pt"), lg
        assert tcm("cm_ler", lg).count("\n") == 3, f"cm_ler/{lg}: devem ser 4 itens"
        assert "CRI = C50/D50" in tcm("cm_aviso", lg) and "2026-11-10" in tcm("cm_aviso", lg)


def test_sem_migracao_e_razao_de_sucessao():
    from src.condicao_media import contagem_migracao, resumo_migracao

    un = tabela_condicao(["ITA", "KOR", "DEU"])
    zero = tabela_condicao(["ITA", "KOR", "DEU"], migracao="zero")
    rm = resumo_migracao(un, zero).set_index("pais")
    # 2024 é o mesmo ponto de partida nos dois
    z24 = zero[(zero.ano == 2024) & (zero.cenario == "tendencia")].set_index("pais").n_estrela
    assert (rm.n_2024 - z24).abs().max() < 1e-9
    assert abs(rm.loc["ITA", "n_2074_t_com"] - 0.45) < 0.01 and abs(rm.loc["ITA", "n_2074_t_sem"] - 0.36) < 0.01
    assert abs(rm.loc["DEU", "n_2074_t_sem"] - 0.51) < 0.01
    assert (rm.e_var_sem < rm.e_var_com).all()
    c = contagem_migracao(rm.reset_index())
    assert c["cai"] == 3 and c["total"] == 3 and c["a74s"] == 3
    r = un[(un.pais == "ITA") & (un.ano == 2024) & (un.cenario == "tendencia")].iloc[0]
    assert abs(r.A_D - r.A / r.D) < 1e-12


def test_tabela_do_modelo_abstrato():
    from src.i18n_urss import PREMISSAS

    for lg, texto in PREMISSAS.items():
        assert "| G4 | 333 | 143 | 87 | 17 |" in texto, lg
        assert "| 0% | 57% | 74% | 95% |" in texto, lg


def test_razao_de_suporte():
    from src.condicao_media import contagem_suporte, razao_suporte

    sr = razao_suporte(["ITA", "KOR", "CRI", "PRY"]).set_index("pais")
    assert list(sr.index) == ["ITA", "KOR", "CRI"]  # PRY não tem perfil NTA: fica de fora
    # mesmos valores de scripts/validar_razao_suporte_lee_mason.py (perfil próprio constante)
    esperado = {"ITA": (0.713, 0.581, 0.559, 0.556, 0.601), "KOR": (0.853, 0.707, 0.652, 0.581, 0.625),
                "CRI": (0.737, 0.682, 0.654, 0.526, 0.578)}
    for iso, v in esperado.items():
        r = sr.loc[iso]
        obtido = (r.sr_2024, r.sr_2050_t, r.sr_2050_m, r.sr_2099_t, r.sr_2099_m)
        assert all(abs(a - b) < 0.0006 for a, b in zip(obtido, v)), (iso, obtido)
    assert contagem_suporte(sr.reset_index()) == {"total": 3, "antes": 3, "depois": 3, "hoje": 3}
    # contagens citadas no texto da página para os 21 países
    assert contagem_suporte(razao_suporte()) == {"total": 21, "antes": 20, "depois": 18, "hoje": 20}


def test_cuidadores_por_80_mais_nos_30_paises():
    r = resumo_2099(tabela_condicao())
    assert len(r) == 30 and r[["e80_2024", "e80_2099_meta", "e80_2099_tendencia"]].notna().all().all()
    assert (r.e80_2099_tendencia < r.e80_2024).all()


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
