"""
Testes do Fator_Alocativo líquido, de L, λ (proxy) e do EIS (11/12/2026) e os testes F2/F5/F7/F8/F10 do PQDF-N*.
Rodar da raiz do repositório:  python test_indices_sistemicos.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))

import gerar_indices_sistemicos as g
from src.glocalizacao import fator_l, lambda_proxy
from src.nta_derivados import perfil
from src.nta_transferencias import (ARQUIVO, capital_humano_por_crianca, fator_alocativo_liquido, investimento_sobre_consumo,
                                    paises, serie)


def test_arquivo_bruto_tem_91_idades_e_24_paises():  # + GBR só com TGI (19/12/2026)
    linhas = ARQUIVO.read_text(encoding="utf-8").splitlines()[1:]
    assert len(linhas) == 105  # + YL de BRA, DEU, FRA, ITA, POL e SWE nos anos do portal (25/12/2026); + YL de IDN 2005, RUS 2016 e USA 2011 (24/12/2026); + 3 linhas CTG (consumo no ano das transferências: CHL 1997, CHN 2009, DEU 2003; 19/12/2026)
    for ln in linhas:
        p = ln.split(";")
        v = [float(x) for x in p[6].split(",")]
        assert len(v) == 91 and (p[1] == "TGN" or all(x >= 0 for x in v)), (p[0], p[1])  # TGN (Coreia, líquida) pode ser negativa
    assert len(paises("C")) == 24 and len(paises("IHC")) == 24
    assert len(set(paises("TGI")) & set(paises("TGO"))) == 19  # KOR passou a TGN (KOSIS 2024)


def test_consumo_coincide_com_o_arquivo_de_perfis_nos_mesmos_anos():
    # JPN (IPSS 2019) e KOR (KOSIS 2024), e desde 24/12/2026 IDN, RUS, USA e VNM, e desde 25/12/2026 BRA, DEU, FRA, ITA, POL e SWE, usam anos mais novos no arquivo de perfis; os demais coincidem até o arredondamento
    for iso in paises("C"):
        p = perfil(iso, "C")
        if p is None or iso in ("JPN", "KOR", "IDN", "RUS", "USA", "VNM", "BRA", "DEU", "FRA", "ITA", "POL", "SWE"):
            continue
        ano, c = serie(iso, "C")
        assert ano == p[0], iso
        r = c[:91] / p[1][:91]
        r = r[np.isfinite(r)]
        assert np.allclose(r, r.mean(), rtol=2e-3), iso  # mesma forma, no máximo uma constante de unidade


def test_fator_alocativo_liquido_replica_a_conta():
    f = fator_alocativo_liquido("ITA")
    ti, to = serie("ITA", "TGI")[1], serie("ITA", "TGO")[1]
    from src.projecao import ANO_BASE, projetar
    pop = projetar("ITA").pop.sum(axis=0)[:, 2024 - ANO_BASE]
    j = ((ti - to)[:26] * pop[:26]).sum()
    i = ((ti - to)[65:] * pop[65:]).sum()
    assert abs(f["fa_liq"] - j / i) < 1e-12 and 0 < f["fa_liq"] < 1
    assert fator_alocativo_liquido("NGA") is None and fator_alocativo_liquido("PRY") is None
    # Reino Unido (19/12/2026): o portal só traz as transferências recebidas (TGI, 2015); só a variante em benefícios
    g = fator_alocativo_liquido("GBR")
    assert g is not None and g["fa_liq"] is None and g["liq_0_25"] is None and g["ano_tg"] == 2015
    assert g["fa_ben"] is not None and g["fa_ben"] > 0


def test_l_lambda_e_eis():
    for iso in ("ARG", "BRA", "DEU", "MEX", "THA", "VNM"):
        assert 0 <= fator_l(iso) <= 1 and lambda_proxy(iso) > 0
    assert fator_l("NGA") is None and lambda_proxy("NGA") is not None
    df = g.calcular()
    for iso, r in df.dropna(subset=["EIS"]).iterrows():
        assert abs(r.EIS - r.ihc_sobre_c65 * r.L / (1 + r["lambda"])) < 1e-3 * max(1, r.EIS), iso
    assert df.loc["NGA", "EIS"] != df.loc["NGA", "EIS"]  # NaN: sem L
    assert g.regime_eis(0.13) == "Equilíbrio sustentável" and g.regime_eis(0.1) == "Tensão moderada"
    assert g.regime_eis(0.05) == "Alerta crítico" and g.regime_eis(0.04) == "Colapso avançado" and g.regime_eis(None) is None


def test_csv_gravado_bate_com_o_calculo():
    csv = pd.read_csv(RAIZ / "data" / "processed" / "indices_sistemicos_2024.csv", index_col=0)
    df = g.calcular()
    assert list(csv.index) == list(df.index) and len(csv) == 30
    assert np.allclose(csv.EIS.dropna(), df.EIS.dropna().round(4), atol=1e-6)
    assert np.allclose(csv.fa_liquido.dropna(), df.fa_liquido.dropna().round(4), atol=1e-6)


def test_capital_humano_por_crianca_e_investimento():
    for iso in paises("IHC"):
        r, i = capital_humano_por_crianca(iso), investimento_sobre_consumo(iso)
        assert r is not None and 0.03 < r["razao"] < 0.4, iso
        assert i is not None and i["ihc_sobre_c65"] > 0, iso


def test_resultados_dos_testes_pqdf_gravados():
    r = json.loads((RAIZ / "docs" / "testes_pqdf_n_estrela.json").read_text(encoding="utf-8"))
    for k in ("F1", "F2", "F4", "F5", "F7", "F8", "F10"):
        assert k in r, k
    assert set(r["nao_executados"]) == {"F3", "F6", "F9"}
    assert r["F5"]["limiar_extensas_paises"] == 3 and all(v["extensas_pelo_limiar"] for v in r["F5"]["por_ajuste_isolado"].values())
    assert r["F10"]["tfr_abaixo_de_1,5_por_5_anos"]["n"] == 5 and set(r["F10"]["paises_do_subconjunto_baixo"]) == {"DEU", "ITA", "JPN", "KOR", "POL"}
    assert set(r["F2"]["por_medida"]) == {"TFR", "NRR", "crescimento_2024_2049", "OADR"}


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
