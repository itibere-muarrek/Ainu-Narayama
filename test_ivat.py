"""
Teste do cálculo do IES e do IVAT (src/ivat.py): fórmulas e saídas em data/ivat/processed/.
Uso:  python test_ivat.py   (ou pytest test_ivat.py)
"""

from pathlib import Path

import numpy as np
import pandas as pd

from src import ivat as iv

OUT = Path(__file__).resolve().parent / "data" / "ivat" / "processed"


def test_formulas():
    assert iv.ngii_normalizado(1.0) == 0.5
    assert np.isclose(iv.ngii_normalizado(30.9364), 30.9364 / 31.9364)
    assert np.isclose(iv.nucleo(0.5, 0.4, 0.8), (0.5 * 0.4 * 0.8) ** (1 / 3))
    # IES setorial = L × núcleo × 1/(1+λ)
    assert np.isclose(iv.ies_setorial(0.8, 1.0, 0.5), 0.2)
    # exemplo do Anexo 7: 0,55 / 0,34 − 1 = 61,8%
    assert np.isclose(iv.ivat(0.55, 0.34), 0.6176, atol=1e-4)
    assert iv.ivat(0.3, 0.3) == 0
    assert np.isclose(iv.ajustar_tau(0.10, 0.2), 0.12)
    assert iv.ajustar_tau(0.10, 0.0) == 0.10


def test_ies_pais():
    p = pd.read_csv(OUT / "ies_pais.csv")
    assert len(p) == 30 and p.codigo.is_unique
    assert p.g_ngii.between(0, 1).all()
    v = p.dropna(subset=["ies"])
    assert v.ies.between(0, 1).all()
    assert np.allclose(v.ies, v.L * np.cbrt(v.g_ngii * v.ncii * v.nsii), atol=1e-3)
    # sem NCII (decisão de 13/12/2026: n/d)
    assert p.set_index("codigo").loc[["ZAF", "COD", "SAU"], "ies"].isna().all()
    r = p.set_index("codigo").ressalva_ncii.fillna("")
    assert r["CHN"] and r["VNM"] and not r["BRA"]
    # CRI e PRY: NCII provisório do Latinobarómetro (decisão de 14/12/2026)
    assert r["CRI"].startswith("provisório") and r["PRY"].startswith("provisório")


def test_ies_setor():
    s = pd.read_csv(OUT / "ies_setor.csv")
    assert not s.duplicated(["codigo", "setor"]).any()
    assert (s.ano_setor == iv.ANO_SETOR).all()
    assert set(s[s.tipo == "tabela_7_1"].setor) == set(iv.GRUPOS_7_1)
    assert s[s.tipo == "ocde"].setor.nunique() == 45
    v = s.dropna(subset=["ies_setor"])
    assert v.ies_setor.between(0, 1).all()
    assert np.allclose(v.ies_setor, v.L_setor * v.nucleo / (1 + v.lambda_setor), atol=1e-3)


def test_matriz():
    m = pd.read_csv(OUT / "ivat_matriz.csv")
    assert not m.duplicated(["pais_a", "pais_b", "setor"]).any()
    assert (m.pais_a != m.pais_b).all()
    assert m.loc[m.ies_b == 0, "ivat"].isna().all(), "IES(B) = 0 deve dar IVAT n/d"
    assert np.isfinite(m.ivat.dropna()).all()
    ok = m[(m.ies_a >= 1e-3) & (m.ies_b >= 1e-3)]  # IES gravado com 6 casas: comparar só onde o arredondamento não pesa
    assert np.allclose(1 + ok.ivat, ok.ies_a / ok.ies_b, rtol=1e-2)
    # antissimetria multiplicativa: (1 + IVAT(A/B)) × (1 + IVAT(B/A)) = 1
    x = ok.merge(ok, left_on=["pais_a", "pais_b", "setor"], right_on=["pais_b", "pais_a", "setor"])
    assert np.allclose((1 + x.ivat_x) * (1 + x.ivat_y), 1, rtol=1e-2)
    c = pd.read_csv(OUT / "ivat_cobertura.csv")
    assert c.cobertura.dropna().between(0, 1).all()


def test_regra_tau():
    from src import ivat_cenarios as cen
    assert np.isclose(cen.gap_simetrico(0.55, 0.34), 0.21 / 0.89)
    assert cen.gap_simetrico(0.3, 0.3) == 0
    tr = cen.trajetoria_tau(np.array([0.1]), np.array([0.2]), alpha=1.0, teto=None, c=0.0, periodos=(0, 1, 2))
    assert np.isclose(tr[1][0], 0.12) and np.isclose(tr[2][0], 0.144)
    # teto limita τ(0) e cada passo
    tr = cen.trajetoria_tau(np.array([0.8, -0.8]), np.array([0.5, 0.5]), alpha=1.0, teto=0.5, c=0.0, periodos=(0, 5))
    assert np.allclose(tr[0], [0.5, -0.5]) and np.allclose(tr[5], [0.5, -0.5])
    # convergência total (c = 1): gap some depois do 1º passo
    tr = cen.trajetoria_tau(np.array([0.1]), np.array([0.2]), alpha=1.0, teto=None, c=1.0, periodos=(1, 5))
    assert np.isclose(tr[1][0], 0.12) and np.isclose(tr[5][0], 0.12)
    # NGII com teto 1 e N*/(1+N*)
    assert cen.escala_ngii(np.array([0.5, 3.0]), None, "ngii_teto1").tolist() == [0.5, 1.0]
    assert np.isclose(cen.escala_ngii(None, 1.0, "nstar_norm"), 0.5)


def test_cenarios():
    from src import ivat_cenarios as cen
    c = pd.read_csv(OUT / "ies_cenarios.csv")
    assert c.groupby(["escala_ngii", "fator_lambda"]).ngroups == 6
    base = c[(c.escala_ngii == "ngii_norm") & (c.fator_lambda == "com")].set_index(["codigo", "setor"]).ies_setor
    s = pd.read_csv(OUT / "ies_setor.csv").set_index(["codigo", "setor"]).ies_setor
    assert np.allclose(base.reindex(s.index), s, rtol=0, atol=1e-4, equal_nan=True), "variante-base deve reproduzir ies_setor.csv"
    sem = c[(c.escala_ngii == "ngii_norm") & (c.fator_lambda == "sem")].set_index(["codigo", "setor"]).ies_setor
    par = pd.concat([sem.rename("sem"), base.rename("com")], axis=1).dropna()
    assert (par["sem"] >= par["com"] - 1e-9).all(), "sem 1/(1+λ) o IES não pode cair"

    t = pd.read_csv(OUT / "tau_cenarios.csv", dtype={"teto": str})
    assert t.groupby(["gap", "alpha", "teto", "convergencia"]).ngroups == 72
    assert set(t["T"]) == set(cen.PERIODOS)
    base = t[t.cenario_base]
    assert base.groupby(["gap", "alpha", "teto", "convergencia"]).ngroups == 1, "um único cenário-base"
    assert base.tau_ponderado.abs().max() <= cen.CENARIO_BASE["teto"] + 1e-9
    for teto in ("1.0", "0.5", "0.25"):
        v = t[t.teto == teto][["tau_ponderado", "tau_mediana"]].abs().max().max()
        assert v <= float(teto) + 1e-9, f"τ acima do teto {teto}"


def test_automacao():
    from src import ivat_automacao as aut
    a = pd.read_csv(OUT / "automacao_medidas.csv")
    assert a.s_L.dropna().between(0, 1, inclusive="right").all(), "parte do trabalho fora de (0, 1]"
    v = a.dropna(subset=["s_L"])
    assert np.allclose(1 / (1 + v.lambda_capital), v.s_L, atol=1e-3), "com λ_capital, 1/(1+λ) deve ser s_L"
    if not aut.IFR.exists():
        assert a.lambda_robos.isna().all(), "sem o arquivo da IFR, λ_robos deve ficar n/d"
    d = pd.read_csv(OUT / "ivat_automacao.csv")
    assert set(d.medida) == set(aut.MEDIDAS)
    k = d.dropna(subset=["ivat_total", "fator_glocalizacao", "fator_social", "fator_automacao"])
    prod = (1 + k.fator_glocalizacao) * (1 + k.fator_social) * (1 + k.fator_automacao)
    assert np.allclose(prod, 1 + k.ivat_total, rtol=1e-3), "a decomposição deve reproduzir o IVAT"
    # a medida "relativo" reproduz a matriz IVAT da fórmula-base
    m = pd.read_csv(OUT / "ivat_matriz.csv").set_index(["pais_a", "pais_b", "setor"]).ivat
    r = k[k.medida == "relativo"].set_index(["pais_a", "pais_b", "setor"]).ivat_total
    j = pd.concat([r.rename("r"), m.rename("m")], axis=1, join="inner").dropna()
    j = j[j.m > -0.99]
    assert np.allclose(1 + j.r, 1 + j.m, rtol=2e-3)
    p = pd.read_csv(OUT / "ivat_peso_fatores.csv")
    soma = p[["fator_glocalizacao", "fator_social", "fator_automacao"]].sum(axis=1)
    assert np.allclose(soma, 1, atol=0.02), "os pesos dos três fatores somam 1"


def test_encargos():
    if not (OUT / "encargos_pais.csv").exists():
        return
    p = pd.read_csv(OUT / "encargos_pais.csv")
    assert len(p) == 30 and p.codigo.is_unique
    for c in ("trabalho", "automacao", "ambiente", "ie"):
        assert p[c].dropna().between(0, 1).all(), f"{c} fora de [0, 1]"
    assert p.favorecimento_maquina.dropna().between(-1, 1).all()
    if "tau_efetivo" in p:
        assert p.tau_efetivo.dropna().between(0, 1).all(), "τ efetivo fora de [0, 1]"
        v = p.dropna(subset=["tau_efetivo", "automacao_emtr"])
        assert np.allclose(v.assimetria_pp, 100 * v.tau_efetivo - v.automacao_emtr, atol=0.05)
    assert p.loc[p.n_blocos < 3, "ie"].isna().all(), "IE só com 3 ou 4 blocos"
    v = p[p.n_blocos == 3]
    assert np.allclose(v.ie, v[["trabalho", "automacao", "ambiente"]].mean(axis=1), atol=1e-3), "IE = 3 blocos"
    if "farol_automacao" in p:
        f = p.dropna(subset=["assimetria_pp"])
        assert (f.loc[f.assimetria_pp > 5, "farol_automacao"] == "máquina favorecida").all()
        assert (f.loc[f.assimetria_pp.abs() <= 5, "farol_automacao"] == "isonomia").all()
    m = pd.read_csv(OUT / "ivat_encargos.csv")
    k = m.dropna(subset=["ivat_encargos"])
    assert np.allclose(1 + k.ivat_encargos, k.ie_a / k.ie_b, rtol=1e-3)
    x = m.merge(m, left_on=["pais_a", "pais_b"], right_on=["pais_b", "pais_a"]).dropna(subset=["gap_automacao_x"])
    assert np.allclose(x.gap_automacao_x, -x.gap_automacao_y, atol=1e-3), "gap de automação deve ser antissimétrico"


def test_l_territorial():
    if not (OUT / "l_territorial.csv").exists():
        return
    from src import l_territorial as lt
    t = pd.read_csv(OUT / "l_territorial.csv")
    assert len(t) == 30 and t.codigo.is_unique
    for c in ("G", "A", "D", "um_menos_R", "L_unico", "L_unico_arit", "fator_territorial"):
        assert t[c].dropna().between(0, 1).all(), f"{c} fora de [0, 1]"
    assert (t.L_unico.dropna() <= 1).all(), "L é penalização: nunca acima de 1"
    assert t["T"].isna().all(), "T ainda sem fonte: deve ficar n/d"
    assert t.loc[t.n_componentes < 4, "L_unico"].isna().all()
    v = t.dropna(subset=["L_unico"])
    comp = v[["G", "A", "D", "um_menos_R"]].clip(lower=lt.PISO)
    assert np.allclose(v.L_unico, comp.prod(axis=1) ** 0.25, atol=1e-3), "L único = média geométrica com piso"
    assert np.allclose(v.indice_alteracao, 1 - v.L_unico, atol=1e-4)
    assert np.allclose(v.G, v.L_atual.clip(0, 1), atol=1e-4), "G é o L atual"
    c = pd.read_csv(OUT / "ivat_l_comparacao.csv").dropna(subset=["ivat_atual", "ivat_com_territorial", "ft_a", "ft_b"])
    c = c[(c.ivat_atual > -0.99) & (c.ivat_atual < 50)]
    assert np.allclose(1 + c.ivat_com_territorial, (1 + c.ivat_atual) * c.ft_a / c.ft_b, rtol=1e-3)


def test_trabalhista():
    if not (OUT / "trabalhista_pais.csv").exists():
        return
    p = pd.read_csv(OUT / "trabalhista_pais.csv")
    assert len(p) == 30 and p.codigo.is_unique
    v = p.dropna(subset=["custo_dever_hora"])
    soma = v[["tau", "ferias", "rescisao", "decimo_terceiro"]].sum(axis=1)
    assert np.allclose(v.deveres_sobre_salario, soma, atol=1e-3)
    assert np.allclose(v.custo_dever_hora, (1 + soma) / v.horas, atol=1e-3)
    assert v.horas.between(20, 70).all(), "horas semanais fora do plausível"
    s = pd.read_csv(OUT / "ivat_trabalhista.csv")
    # regra única (autor, 21/12/2026): falta com sinal nos dois sentidos
    assert (s.gap > 0).any() and (s.gap < 0).any(), "falta com sinal nos dois sentidos"
    k = s.dropna(subset=["s_L_b"])
    assert np.allclose(k.sobretaxa_trabalhista, k.s_L_b * k.gap, atol=1e-5)
    k = p.set_index("codigo")
    x = s[s.horas_b_setor.isna()] if "horas_b_setor" in s else s
    cc = (1 + k.deveres_sobre_salario) / k.horas  # sem o arredondamento da coluna gravada
    esperado = (cc.reindex(x.pais_a).to_numpy() / cc.reindex(x.pais_b).to_numpy() - 1)
    assert np.allclose(x.gap, esperado, atol=1e-3)
    # triangulação: horas nunca abaixo da OIT nem das médias oficiais/pesquisas
    assert (p.horas.dropna() >= p.horas_oit.fillna(0)[p.horas.notna()] - 1e-6).all()
    if "horas_b_setor" in s:
        y = s.dropna(subset=["horas_b_setor"])
        assert (y.horas_b_setor >= k.horas.reindex(y.pais_b).to_numpy() - 1e-6).all()


if __name__ == "__main__":
    for f in (test_formulas, test_ies_pais, test_ies_setor, test_matriz, test_regra_tau, test_cenarios,
              test_automacao, test_encargos, test_l_territorial, test_trabalhista):
        f()
        print(f"[ok] {f.__name__}")
