"""
IVAT, fase 2: IES por país e por setor e matriz IVAT(A/B, X), a partir da base de data/ivat/processed/.

Fórmulas (EcoPol v6, V.V, Cap. 11, Apêndice 2 e Anexo 7), com as decisões do autor de 13/12/2026:
  g          = NGII_Obs / (1 + NGII_Obs)                          NGII levado a (0, 1); NGII = 1 → 0,5
  IES(A)     = L(A) × (g × NCII × NSII)^(1/3)                      fórmula V.V, por país
  IES(A, X)  = L(A, X) × (g × NCII × NSII)^(1/3) × 1/(1 + λ(A, X)) IES setorial; o fator 1/(1 + λ) não está na V.V
  IVAT(A/B, X) = IES(A, X) / IES(B, X) − 1
  τ(T+1)     = τ(T) × [1 + α · IES_gap], α = 1,0                    (11.2; IES_gap ainda sem definição operacional)

Ano: L e λ setoriais de 2022 (último ano com os dois); NGII, NSII e NCII no último ano de cada fonte.
Setores: os 45 da OCDE (ISIC rev. 4) e os 7 grupos da Tabela 7.1 do EcoPol (GRUPOS_7_1), agregados a partir das
somas de produção, exportação, importação, emprego e valor adicionado (não pela média dos IES).
Parceiros B: só os países do AINU com dados setoriais (27). NCII ausente (ZAF, COD, SAU) → IES n/d; CRI e PRY com NCII provisório do Latinobarómetro 2015.
CHN e VNM: NCII com ressalva (confiança institucional declarada de 90% a 93%), valor mantido.

Saídas (data/ivat/processed/): ies_pais.csv, ies_setor.csv, ivat_matriz.csv, ivat_cobertura.csv.
Uso:  python -m src.ivat
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
BASE = RAIZ / "data" / "ivat"
OUT = BASE / "processed"

ANO_SETOR = 2022
ALPHA = 1.0
# Núcleo de calibração (decisão do autor de 14/12/2026): países com NTA completo e todos os componentes
NUCLEO_CALIBRACAO = ["ARG", "AUS", "BRA", "CHL", "CHN", "CRI", "DEU", "FRA", "IDN", "ITA", "JPN", "KOR", "MEX", "POL",
                     "SWE", "THA", "USA"]
RESSALVA_NCII = {"CHN": "confiança institucional declarada de 90%", "VNM": "confiança institucional declarada de 93%"}

# Tabela 7.1 do EcoPol (Anexo 7) → setores da OCDE (ISIC rev. 4)
GRUPOS_7_1 = {
    "G1_eletronicos": ("Eletrônicos e Componentes", ["C26"]),
    "G2_vestuario": ("Vestuário e Têxtil", ["C13T15"]),
    "G3_autopecas": ("Autopeças", ["C29"]),
    "G4_alimentos_processados": ("Alimentos Processados", ["C10T12"]),
    "G5_farmaceuticos": ("Farmacêuticos e Saúde", ["C21"]),
    "G6_maquinas": ("Máquinas e Equipamentos", ["C27", "C28"]),
    "G7_alimentos_frescos": ("Produtos Orgânicos / Alimentos Frescos", ["A01_02", "A03"]),
}


def ngii_normalizado(ngii):
    """NGII / (1 + NGII): leva o NGII_Obs (0,3 a 31) a (0, 1), preservando a ordem."""
    return ngii / (1 + ngii)


def nucleo(g, ncii, nsii):
    """(g × NCII × NSII)^(1/3): média geométrica dos três pilares do IES."""
    return np.cbrt(g * ncii * nsii)


def ies_setorial(L_setor, lambda_setor, nuc):
    """IES(A, X) = L(A, X) × núcleo(A) × 1/(1 + λ(A, X))."""
    return L_setor * nuc / (1 + lambda_setor)


def ivat(ies_a, ies_b):
    """IVAT(A/B, X) = IES(A, X) / IES(B, X) − 1."""
    return ies_a / ies_b - 1


def ajustar_tau(tau, ies_gap, alpha=ALPHA):
    """τ(T+1) = τ(T) × [1 + α · IES_gap] (11.2). A definição de IES_gap é decisão pendente do autor."""
    return tau * (1 + alpha * ies_gap)


def calcular_ies_pais(p: pd.DataFrame) -> pd.DataFrame:
    p = p.copy()
    p["g_ngii"] = ngii_normalizado(p["ngii_obs"])
    p["nucleo"] = nucleo(p["g_ngii"], p["ncii"], p["nsii"])
    p["ies"] = p["L"] * p["nucleo"]
    p["ressalva_ncii"] = p["codigo"].map(RESSALVA_NCII).fillna("")
    if "fonte_ncii" in p:  # Latinobarómetro: NCII provisório (decisão de 14/12/2026)
        lb = p["fonte_ncii"].astype(str).str.startswith("LB")
        p.loc[lb, "ressalva_ncii"] = "provisório: Latinobarómetro " + p.loc[lb, "fonte_ncii"].str[2:]
    p["nucleo_calibracao"] = p["codigo"].isin(NUCLEO_CALIBRACAO)
    cols = ["codigo", "ngii_obs", "g_ngii", "ncii", "ano_wvs", "nsii", "ano_wgi", "L", "lambda", "nucleo", "ies",
            "ressalva_ncii", "nucleo_calibracao"]
    return p[cols].round({"g_ngii": 4, "nucleo": 4, "ies": 4})


def _agregar_grupos(s: pd.DataFrame) -> pd.DataFrame:
    """Linhas dos grupos da Tabela 7.1: L e λ refeitos sobre as somas dos setores do grupo."""
    s = s.copy()
    s["va_tim"] = s["valu_empn"] * s["empn"]  # VA do TiM (US$ × milhares), mesma base do λ
    total = s[s.setor == "_T"].set_index("codigo")["valu_empn"]
    linhas = []
    for grupo, (_, setores) in GRUPOS_7_1.items():
        sub = s[s.setor.isin(setores)].groupby("codigo")
        a = sub[["prod", "exgr", "imgr", "valu", "empn", "va_tim"]].sum(min_count=1)
        # λ só quando todos os setores do grupo têm emprego medido
        completo = sub["empn"].count() == len(setores)
        uso = a["prod"] - a["exgr"] + a["imgr"]
        L = (1 - a["imgr"] / uso.where(uso > 0)).clip(0, 1)
        lam = (a["va_tim"] / a["empn"]) / total.reindex(a.index)
        linhas.append(pd.DataFrame({"codigo": a.index, "setor": grupo, "L_setor": L.values,
                                    "lambda_setor": lam.where(completo).values, "valu": a["valu"].values}))
    return pd.concat(linhas, ignore_index=True)


def calcular_ies_setor(ies_p: pd.DataFrame, s: pd.DataFrame, ano: int = ANO_SETOR) -> pd.DataFrame:
    s = s[(s.ano == ano)]
    base = s[s.setor != "_T"][["codigo", "setor", "L_setor", "lambda_setor", "valu"]].assign(tipo="ocde")
    grupos = _agregar_grupos(s).assign(tipo="tabela_7_1")
    t = pd.concat([base, grupos], ignore_index=True)
    t = t.merge(ies_p[["codigo", "nucleo", "ressalva_ncii"]], on="codigo", how="left")
    t["ies_setor"] = ies_setorial(t["L_setor"], t["lambda_setor"], t["nucleo"])
    t["ano_setor"] = ano
    nomes = {k: v[0] for k, v in GRUPOS_7_1.items()}
    t["nome_grupo"] = t["setor"].map(nomes).fillna("")
    cols = ["codigo", "setor", "tipo", "nome_grupo", "ano_setor", "valu", "L_setor", "lambda_setor", "nucleo",
            "ies_setor", "ressalva_ncii"]
    return t[cols].round({"L_setor": 4, "lambda_setor": 4, "nucleo": 6, "ies_setor": 6}).sort_values(["codigo", "tipo", "setor"])


def _imports_grupos(b: pd.DataFrame) -> pd.DataFrame:
    linhas = [b]
    for grupo, (_, setores) in GRUPOS_7_1.items():
        g = b[b.setor.isin(setores)].groupby(["codigo", "parceiro"], as_index=False)["imgr_musd"].sum()
        linhas.append(g.assign(setor=grupo))
    return pd.concat(linhas, ignore_index=True)[["codigo", "parceiro", "setor", "imgr_musd"]]


def calcular_matriz(ies_s: pd.DataFrame, b: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    v = ies_s.dropna(subset=["ies_setor"])[["codigo", "setor", "ies_setor"]]
    m = v.merge(v, on="setor", suffixes=("_a", "_b")).query("codigo_a != codigo_b")
    m = m.rename(columns={"codigo_a": "pais_a", "codigo_b": "pais_b", "ies_setor_a": "ies_a", "ies_setor_b": "ies_b"})
    # IES(B) = 0 (L_setor = 0: setor sem produção doméstica em B) → IVAT n/d
    m["ivat"] = ivat(m["ies_a"], m["ies_b"].where(m["ies_b"] > 0)).round(6)
    imp = _imports_grupos(b).rename(columns={"codigo": "pais_a", "parceiro": "pais_b", "imgr_musd": "imgr_a_de_b_musd"})
    m = m.merge(imp, on=["pais_a", "pais_b", "setor"], how="left")
    m = m[["pais_a", "pais_b", "setor", "ies_a", "ies_b", "ivat", "imgr_a_de_b_musd"]]

    # cobertura: que parte das importações de A no setor vem de parceiros com IES calculado
    tot = _imports_grupos(b).query("parceiro != codigo").groupby(["codigo", "setor"])["imgr_musd"].sum()
    com_ies = m.groupby(["pais_a", "setor"])["imgr_a_de_b_musd"].sum()
    com_ies.index = com_ies.index.set_names(["codigo", "setor"])
    c = pd.DataFrame({"imgr_total_musd": tot, "imgr_parceiros_com_ies_musd": com_ies}).dropna(subset=["imgr_total_musd"])
    c["cobertura"] = (c["imgr_parceiros_com_ies_musd"] / c["imgr_total_musd"].where(c["imgr_total_musd"] > 0)).round(4)
    c["ano_bilateral"] = int(b["ano"].iloc[0])
    return m.sort_values(["pais_a", "setor", "pais_b"]), c.reset_index()


def main() -> None:
    p = pd.read_csv(OUT / "painel_pais.csv")
    s = pd.read_csv(OUT / "painel_setor.csv")
    b = pd.read_csv(BASE / "raw" / "oecd_bilateral.csv")
    ies_p = calcular_ies_pais(p)
    ies_s = calcular_ies_setor(ies_p, s)
    m, c = calcular_matriz(ies_s, b)
    kw = dict(index=False, lineterminator="\n")
    ies_p.to_csv(OUT / "ies_pais.csv", **kw)
    ies_s.to_csv(OUT / "ies_setor.csv", **kw)
    m.to_csv(OUT / "ivat_matriz.csv", **kw)
    c.to_csv(OUT / "ivat_cobertura.csv", **kw)
    print(f"[ok] ies_pais.csv: IES em {ies_p.ies.notna().sum()} de {len(ies_p)} países")
    print(f"[ok] ies_setor.csv: {ies_s.ies_setor.notna().sum()} IES setoriais ({ies_s[ies_s.ies_setor.notna()].codigo.nunique()} países, ano {ANO_SETOR})")
    print(f"[ok] ivat_matriz.csv: {len(m)} pares A/B × setor")
    print(f"[ok] ivat_cobertura.csv: {len(c)} linhas país × setor")

    # cenários (src/ivat_cenarios.py)
    from src import ivat_cenarios as cen
    n_estrela = pd.read_csv(RAIZ / "data" / "processed" / "n_index_2024.csv").set_index("codigo")["n_estrela"]
    ies_c = cen.ies_cenarios(p, n_estrela, ies_s[["codigo", "setor", "tipo", "L_setor", "lambda_setor"]])
    tau_c = cen.tau_cenarios(m, ies_s, list(GRUPOS_7_1))
    ies_c.to_csv(OUT / "ies_cenarios.csv", **kw)
    tau_c.to_csv(OUT / "tau_cenarios.csv", **kw)
    print(f"[ok] ies_cenarios.csv: {len(ies_c)} linhas (6 variantes da fórmula)")
    print(f"[ok] tau_cenarios.csv: {len(tau_c)} linhas ({tau_c.groupby(['gap', 'alpha', 'teto', 'convergencia']).ngroups} cenários do τ)")

    # IVAT de automação: três medidas comparáveis entre países e decomposição (src/ivat_automacao.py)
    from src import ivat_automacao as aut
    b_aut = aut.lambdas(aut.base_setorial(s, GRUPOS_7_1, ANO_SETOR), aut.ler_robos())
    nuc = ies_p.set_index("codigo")["nucleo"]
    pares = m[["pais_a", "pais_b", "setor", "imgr_a_de_b_musd"]]
    dec_g = aut.decompor(b_aut, nuc, pares[pares.setor.isin(list(GRUPOS_7_1))])
    dec_45 = aut.decompor(b_aut, nuc, pares[~pares.setor.isin(list(GRUPOS_7_1))])
    pesos = pd.concat([aut.peso_dos_fatores(dec_g).assign(setores="tabela_7_1"),
                       aut.peso_dos_fatores(dec_45).assign(setores="ocde_45")], ignore_index=True)
    cols_b = ["codigo", "setor", "L_setor", "s_L", "va_trab", "lambda_relativo", "lambda_capital", "lambda_va_usd",
              "lambda_robos"]
    b_aut[cols_b].round(4).sort_values(["codigo", "setor"]).to_csv(OUT / "automacao_medidas.csv", **kw)
    dec_g.to_csv(OUT / "ivat_automacao.csv", **kw)
    pesos.to_csv(OUT / "ivat_peso_fatores.csv", **kw)
    print(f"[ok] ivat_automacao.csv: {len(dec_g)} linhas (grupos da Tabela 7.1 × 4 medidas)")
    print(pesos.to_string(index=False))

    # Fator L único (G × A × D × T × (1 − R))^(1/5), em paralelo ao L atual (src/l_territorial.py)
    from src import l_territorial as lt
    amb = None
    if lt.ARQ.exists():
        k = ies_p.set_index("codigo")
        lt_t = lt.calcular(p["codigo"], pd.read_csv(lt.ARQ), k["L"], k["nucleo"])
        lt_t["nucleo_calibracao"] = lt_t.codigo.isin(NUCLEO_CALIBRACAO)
        lt_t.to_csv(OUT / "l_territorial.csv", **kw)
        amb = lt.ambiente_encargos(lt_t)
        print(f"[ok] l_territorial.csv: L único em {lt_t.L_unico.notna().sum()} de {len(lt_t)} países (4 de 5, sem T)")
        # IVAT por setor antes e depois do fator territorial (decisão 2): 1 + IVAT_novo = (1 + IVAT) × ft_A / ft_B
        ft = lt_t.set_index("codigo")["fator_territorial"]
        c = m[m.setor.isin(list(GRUPOS_7_1))].copy()
        c["ft_a"], c["ft_b"] = c.pais_a.map(ft), c.pais_b.map(ft)
        c["ivat_com_territorial"] = ((1 + c.ivat) * c.ft_a / c.ft_b - 1).round(6)
        c = c.rename(columns={"ivat": "ivat_atual"})
        c[["pais_a", "pais_b", "setor", "ivat_atual", "ft_a", "ft_b", "ivat_com_territorial", "imgr_a_de_b_musd"]].to_csv(
            OUT / "ivat_l_comparacao.csv", **kw)
        print(f"[ok] ivat_l_comparacao.csv: {len(c)} pares (grupos da Tabela 7.1), antes e depois do fator territorial")

    # Índice de Encargos e IVAT de encargos (src/ivat_encargos.py), se a coleta já existir
    arq = BASE / "raw" / "oecd_encargos.csv"
    if arq.exists():
        from src import ivat_encargos as enc
        pe = enc.painel_encargos(p["codigo"], pd.read_csv(arq), pd.read_csv(BASE / "raw" / "wgi.csv"), amb)
        me = enc.matriz_encargos(pe, b)
        pe.to_csv(OUT / "encargos_pais.csv", **kw)
        me.to_csv(OUT / "ivat_encargos.csv", **kw)
        print(f"[ok] encargos_pais.csv: IE em {pe.ie.notna().sum()} de {len(pe)} países")
        print(f"[ok] ivat_encargos.csv: {len(me)} pares A × B")

        # Taxa aplicada · bloco trabalhista (src/ivat_trabalhista.py), se a coleta existir
        from src import ivat_trabalhista as tr
        if tr.ARQ.exists():
            tri = pd.read_csv(tr.ARQ_TRI) if tr.ARQ_TRI.exists() else None
            pt = tr.painel_trabalhista(p["codigo"], pd.read_csv(tr.ARQ), pe.set_index("codigo")["tau_efetivo"], tri)
            pt["nucleo_calibracao"] = pt.codigo.isin(NUCLEO_CALIBRACAO)
            sL = tr.participacao_trabalho_setor(s, GRUPOS_7_1, ANO_SETOR)
            st = tr.sobretaxa(pt, sL, list(GRUPOS_7_1), _imports_grupos(b), tr.horas_setor(pt, tri))
            pt.to_csv(OUT / "trabalhista_pais.csv", **kw)
            st.to_csv(OUT / "ivat_trabalhista.csv", **kw)
            print(f"[ok] trabalhista_pais.csv: custo dos deveres por hora em {pt.custo_dever_hora.notna().sum()} países")
            print(f"[ok] ivat_trabalhista.csv: {len(st)} pares A × B × grupo da Tabela 7.1")

            # IVAT aplicado (trabalho + automação) nos 7 grupos (src/ivat_aplicado_setores.py)
            from src import ivat_aplicado_setores as aps
            ap = aps.calcular(st, s, pe, GRUPOS_7_1, ANO_SETOR)
            ap.to_csv(OUT / "ivat_aplicado_setores.csv", **kw)
            print(f"[ok] ivat_aplicado_setores.csv: {len(ap)} linhas, {ap.pais_b.nunique()} parceiros")



if __name__ == "__main__":
    main()
