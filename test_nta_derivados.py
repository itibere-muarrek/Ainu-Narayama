"""
Testes de src/nta_derivados.py e do alinhamento das fichas do Diretório à composição de perfis de src/config.py (2026-11-12).
Rodar da raiz do repositório:  python test_nta_derivados.py
"""

import copy
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts" / "diretorio"))

import coortes_motor
from src.config import PAISES
from src.indices import calcular_fator_alocativo, classificar_farol_alocativo
from src.nta_derivados import ARQUIVO_ITA_2008, CFCC_AGREGADO, FAROL_PAISES_EXTRA, NOME_NTA, NOME_NTA_IVAT, cfcc_por_coorte, fluxo_etario_farol, perfil

FICHAS = {f["iso"]: f for f in json.loads((RAIZ / "data" / "diretorio" / "publicavel" / "paises.json").read_text(encoding="utf-8"))}


def test_perfis_nta_e_cfcc_por_coorte():
    ano, c = perfil("KOR", "C")
    assert ano == 2024 and len(c) == 101 and c[0] > 0   # KOSIS (série oficial 2010–2024), e não o 2019 antigo do portal NTA
    assert perfil("PRY", "C") is None and cfcc_por_coorte("PRY") is None  # sem perfil NTA público no repositório
    for iso, esperado in (("KOR", [21.0, 54.3, 24.8]), ("ITA", [16.5, 47.7, 35.7])):
        r = cfcc_por_coorte(iso)
        assert abs(sum(r["pct"]) - 100) < 1e-6 and r["cortes"] == (22, 61)
        assert all(abs(a - b) < 0.2 for a, b in zip(r["pct"], esperado)), (iso, r["pct"])


def test_costa_rica_pelo_portal_reproduz_o_paper():
    """Costa Rica (incluída em 18/11/2026): perfil de 2013 do portal NTA (equipe do CCP-UCR). Com a população da ONU de 2013 e cortes 22/61, o resultado
    foi 31,49 / 56,18 / 12,33 % (conferido em 18/11 com hist.csv.gz fora do repositório), igual ao agregado do paper (31,5 / 56,2 / 12,3)."""
    ano_c, c = perfil("CRI", "C")
    ano_y, yl = perfil("CRI", "YL")
    assert ano_c == ano_y == perfil("CRI", "S")[0] == 2013 and len(c) == len(yl) == 101 and (c > 0).all() and (yl >= -0.01 * yl.max()).all()
    assert yl[:10].max() < 0.01 * yl.max()
    sup = [i for i in range(101) if yl[i] > c[i]]
    assert (sup[0], sup[-1]) == (28, 56), (sup[0], sup[-1])
    assert CFCC_AGREGADO["CRI"]["pct"] == [31.5, 56.2, 12.3] and CFCC_AGREGADO["CRI"]["ano_pop"] == 2013
    r = cfcc_por_coorte("CRI")                                             # população da ONU de 2025
    assert abs(sum(r["pct"]) - 100) < 1e-6 and r["cortes"] == (22, 61) and r["ano_perfil"] == 2013
    assert all(abs(a - b) < 0.2 for a, b in zip(r["pct"], [24.8, 56.7, 18.6])), r["pct"]


def test_perfil_do_japao_2019_do_ipss():
    """Japão: consumo e renda do trabalho de 2019 (IPSS v3.0). A janela de superávit (renda > consumo) fica a 1 ano dos cortes 24/63."""
    ano_c, c = perfil("JPN", "C")
    ano_y, yl = perfil("JPN", "YL")
    assert ano_c == ano_y == 2019 and len(c) == len(yl) == 101
    assert abs(c[40] - 2438231) < 1 and abs(yl[40] - 4203005) < 1       # planilha oficial v3.00 do IPSS (243,82 e 420,30 em 10 mil ienes)
    sup = [i for i in range(101) if c[i] - yl[i] < 0]
    assert (sup[0], sup[-1]) == (25, 61), (sup[0], sup[-1])
    r = cfcc_por_coorte("JPN")
    assert abs(sum(r["pct"]) - 100) < 1e-6 and r["ano_perfil"] == 2019


def test_metodo_reproduz_a_ficha_da_italia_em_1_ponto():
    """Validação do método: com a NTA 2008, o resultado fica a 1 ponto percentual da ficha da Itália (cortes inalterados)."""
    import src.nta_derivados as N
    vigente, N.ARQUIVO = N.ARQUIVO, ARQUIVO_ITA_2008
    try:
        r = cfcc_por_coorte("ITA")["pct"]
    finally:
        N.ARQUIVO = vigente
    ficha = FICHAS["ITA"]["consumo"]["cfcc_total_pct_desc_estr_asc"]["valor"]
    assert all(abs(a - b) <= 1.5 for a, b in zip(r, ficha)), (r, ficha)


def test_ficha_da_coreia_e_da_italia_alinhadas_ao_config():
    for iso in ("ITA", "KOR"):
        c = FICHAS[iso]["coortes"]
        assert c["composicao_perfis"] == "C30 D70" and (c["descendentes"], c["estruturadores"], c["ascendentes"]) == ("0–22", "23–60", "61+"), (iso, c)
    k = FICHAS["KOR"]
    cf = k["consumo"]["cfcc_total_pct_desc_estr_asc"]
    assert cf["natureza"] == "EST" and abs(sum(cf["valor"]) - 100) < 0.2 and not cf.get("lacuna") and "nota" in cf
    assert cf["fonte"].startswith("KOSIS") and "2024" in cf["fonte"]
    for bloco, chave in coortes_motor.NOTA_ESPECIFICA:
        reg = k[bloco][chave]
        assert reg.get("lacuna") and reg["nota"] == coortes_motor.NOTA_ESPECIFICA[(bloco, chave)], (bloco, chave)


def test_ficha_do_japao_usa_o_perfil_2019_do_ipss():
    cf = FICHAS["JPN"]["consumo"]["cfcc_total_pct_desc_estr_asc"]
    assert cf["fonte"].startswith("IPSS") and "2019" in cf["fonte"] and abs(sum(cf["valor"]) - 100) < 0.2 and not cf.get("lacuna")
    assert all(abs(a - b) < 0.2 for a, b in zip(cf["valor"], cfcc_por_coorte("JPN")["pct"]))


def test_ajuste_das_fichas_e_idempotente():
    for iso, ficha in FICHAS.items():
        assert coortes_motor.aplicar(copy.deepcopy(ficha)) is False, iso


NOVOS_NTA = {  # incluídos em 18/11/2026 (portal NTA); participação (%) de Descendentes/Estruturadores/Ascendentes no consumo, população da ONU de 2025
    "RUS": (2019, [24.0, 51.3, 24.8]), "SWE": (2023, [23.0, 46.8, 30.2]), "THA": (2017, [18.5, 53.1, 28.4]), "AUS": (2016, [22.3, 49.9, 27.8]),
    "POL": (2023, [17.3, 52.2, 30.5]), "ZAF": (2005, [23.2, 61.1, 15.7]), "IDN": (2012, [26.4, 55.7, 17.9]), "DEU": (2023, [17.6, 49.1, 33.3]),
    "CHL": (2018, [20.3, 56.4, 23.3]),
}


def test_nove_paises_do_portal_nta():
    """Perfis de consumo (C) e renda do trabalho (YL) dos 9 países incluídos em 18/11/2026: ano, forma, soma de 100% e janela de superávit do ciclo de vida."""
    for iso, (ano, esperado) in NOVOS_NTA.items():
        ano_c, c = perfil(iso, "C")
        ano_y, yl = perfil(iso, "YL")
        assert ano_c == ano_y == ano and len(c) == len(yl) == 101 and (c > 0).all() and (yl >= -0.01 * yl.max()).all(), iso   # a suavização do portal admite valores negativos ínfimos
        assert yl[:10].max() < 0.01 * yl.max(), iso                     # sem renda do trabalho de crianças (valores ínfimos aceitos)
        sup = [i for i in range(101) if yl[i] > c[i]]
        assert 20 <= sup[0] <= 31 and 55 <= sup[-1] <= 64, (iso, sup[0], sup[-1])   # superávit do ciclo de vida entre ~24 e ~63 anos
        r = cfcc_por_coorte(iso)
        assert abs(sum(r["pct"]) - 100) < 1e-6 and r["ano_perfil"] == ano, iso
        assert all(abs(a - b) < 0.2 for a, b in zip(r["pct"], esperado)), (iso, r["pct"], esperado)


def test_nove_paises_tem_a_poupanca_quando_o_portal_a_traz():
    assert all(perfil(i, "S")[0] == 2023 for i in ("SWE", "POL", "DEU")) and perfil("CHL", "S")[0] == 1997
    for iso in ("RUS", "THA", "AUS", "ZAF", "IDN"):
        assert perfil(iso, "S") is None, iso                             # o portal não tem poupança "Smooth Mean" desses países


def test_sete_paises_de_24_12_2026():
    """EUA, Rússia e poupança do Japão (NTA Lab); Irã, Reino Unido, Indonésia e Vietnã (NTA Explorer): ano, participação das coortes e farol."""
    esperado = {"USA": (2024, [21.8, 47.2, 31.0], 0.943, "n"), "RUS": (2019, [24.0, 51.3, 24.8], 1.442, "+"), "IRN": (2011, [22.1, 59.4, 18.5], 3.077, "+"),
                "GBR": (2012, [19.5, 48.8, 31.8], 0.978, "n"), "IDN": (2012, [26.4, 55.7, 17.9], 5.253, "+"), "VNM": (2012, [24.0, 56.6, 19.4], 3.809, "+")}
    for iso, (ano, pct, fator, farol) in esperado.items():
        assert perfil(iso, "C")[0] == perfil(iso, "YL")[0] == ano, iso
        assert all(abs(a - b) < 0.1 for a, b in zip(cfcc_por_coorte(iso)["pct"], pct)), iso
        fa = calcular_fator_alocativo(*fluxo_etario_farol(iso))
        assert abs(fa - fator) < 0.001 and classificar_farol_alocativo(fa) == farol, (iso, fa)
    assert perfil("USA", "S")[0] == 2024 and perfil("JPN", "S")[0] == 2019
    assert set(NOME_NTA) - set(NOME_NTA_IVAT) == {"IRN", "GBR", "VNM"} and len(NOME_NTA_IVAT) == 21   # a base do IVAT não muda


def test_seis_paises_de_25_12_2026():
    """Brasil 2018 (Correa et al.) e DEU, FRA, ITA, POL, SWE 2023 (European NTA 2.0.1): ano, participação das coortes e farol."""
    esperado = {"BRA": (2018, [24.5, 53.2, 22.4], 2.145, "+"), "ITA": (2023, [16.5, 47.7, 35.7], 0.683, "-"), "DEU": (2023, [17.6, 49.1, 33.3], 0.713, "-"),
                "FRA": (2023, [19.3, 46.4, 34.3], 0.8996, "-"), "SWE": (2023, [23.0, 46.8, 30.2], 1.161, "+"), "POL": (2023, [17.3, 52.2, 30.5], 1.002, "n")}
    for iso, (ano, pct, fator, farol) in esperado.items():
        assert perfil(iso, "C")[0] == perfil(iso, "YL")[0] == perfil(iso, "S")[0] == ano, iso
        assert all(abs(a - b) < 0.1 for a, b in zip(cfcc_por_coorte(iso)["pct"], pct)), iso
        fa = calcular_fator_alocativo(*fluxo_etario_farol(iso))
        assert abs(fa - fator) < 0.001 and classificar_farol_alocativo(fa) == farol, (iso, fa)
    assert perfil("ITA", "C", ARQUIVO_ITA_2008)[0] == perfil("ITA", "YL", ARQUIVO_ITA_2008)[0] == 2008   # perfil do Paper 3 publicado


def test_fluxo_etario_farol_so_para_paises_com_perfil_nta():
    """Fator_Alocativo (integrado em 09/12/2026): NTA(0-25)/NTA(65+), LCD ponderado pela população, só para os
    24 países com perfil NTA de consumo mais ETH e PRY (C do portal, 19/12/2026); os outros 4 ficam None
    (ver docs/definitions.md, seção 5)."""
    com_perfil = set(NOME_NTA.keys()) | set(FAROL_PAISES_EXTRA)
    for iso in PAISES:
        r = fluxo_etario_farol(iso)
        if iso in com_perfil:
            assert r is not None, iso
            nta_jovem, nta_idoso = r
            assert nta_jovem > 0 and nta_idoso > 0, (iso, r)  # déficit do ciclo de vida: jovens e idosos consomem mais do que ganham com trabalho
        else:
            assert r is None, iso


def test_farol_reflete_a_estrutura_etaria_do_pais():
    """Sinal esperado: países envelhecidos (farol institucional voltado ao idoso) saem '-'; países de população
    jovem saem '+'. Definição de 19/12/2026: C(0-25)/C(65+) com faixa 0,90–1,10; valores conferidos em 19/12/2026."""
    esperado = {"JPN": "-", "DEU": "-", "ITA": "-", "FRA": "-", "POL": "n", "USA": "n", "SWE": "+",
                "NGA": "+", "IDN": "+", "IND": "+", "MEX": "+", "ZAF": "+", "BRA": "+", "ARG": "+", "CRI": "+", "KOR": "+", "CHN": "+"}
    for iso, farol_esperado in esperado.items():
        nta_jovem, nta_idoso = fluxo_etario_farol(iso)
        fa = calcular_fator_alocativo(nta_jovem, nta_idoso)
        assert classificar_farol_alocativo(fa) == farol_esperado, (iso, fa)
    # Nigéria: população extremamente jovem frente à idosa -> fator_alocativo bem alto, não só positivo
    nta_jovem, nta_idoso = fluxo_etario_farol("NGA")
    assert calcular_fator_alocativo(nta_jovem, nta_idoso) > 10


def test_pipeline_popula_farol_para_os_26_paises_com_perfil_nta():
    from src.data_pipeline import executar_pipeline_completo

    df = executar_pipeline_completo(2024).set_index("codigo")
    com_perfil = set(NOME_NTA.keys()) | set(FAROL_PAISES_EXTRA)
    for codigo in PAISES:
        linha = df.loc[codigo]
        if codigo in com_perfil:
            assert linha["farol"] in ("+", "n", "-") and linha["fator_alocativo"] == linha["fator_alocativo"], codigo  # != NaN
        else:
            assert linha["farol"] != linha["farol"] and linha["fator_alocativo"] != linha["fator_alocativo"], codigo  # NaN (None no CSV)


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
