"""
Índice de Encargos (IE) e IVAT de encargos, por país (decisão do autor de 13/12/2026: isometria de encargos, quatro
blocos com pesos iguais). Chamado por src/ivat.py.

O que importa é o encargo, não a renda nem o líquido: o IVAT de encargos de A sobre B cresce quando B produz com menos
encargos sobre o trabalho, a automação, o meio ambiente e a regulação do que A.

Blocos (último ano disponível de cada fonte; cada um levado a [0, 1]):
  trabalho   contribuições sociais + impostos sobre a folha, % do PIB (OCDE Global Revenue Statistics); mín–máx
  automacao  taxa efetiva marginal (EMTR) média sobre máquinas (TAN) e software (AWS) (OCDE Corporate Tax
             Statistics); mín–máx. Negativa = subsídio à automação
  ambiente   média geométrica de D (lavoura orgânica) e 1 − R (esgoto tratado) do Fator L (src/l_territorial.py),
             decisão do autor de 14/12/2026; o EPS da OCDE (÷ 6) fica só como referência (coluna ambiente_eps)
  regulacao  RETIRADA do IE em 14/12/2026 (qualidade regulatória do WGI já está no NSII); fica só como referência
IE = média dos três blocos, só com os três.

Farol da automação (provisório, 14/12/2026), sobre assimetria_pp: entre −5 e +5 = isonomia; acima de +5 = máquina
favorecida; abaixo de −5 = trabalho favorecido.

τ efetivo (alíquota de imputação, 14/12/2026) = (contribuições sociais + impostos sobre a folha, % do PIB) ÷
(participação do trabalho na renda, % do PIB, OIT), no mesmo ano: a carga média sobre a renda do trabalho.

"A mágica" (assimetria entre trabalho e automação):
  favorecimento_maquina F = trabalho − automacao (normalizados), entre −1 e 1. F > 0: o trabalho carrega mais encargo
  do que a máquina, em comparação com os outros países da amostra.

Matriz A × B:
  ivat_encargos  = IE(A) / IE(B) − 1
  gap_automacao  = F(B) − F(A)    > 0 quando B favorece mais a máquina sobre o trabalho do que A
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "ivat" / "raw"
BLOCOS = ("trabalho", "automacao", "ambiente")
MIN_BLOCOS = 3
FAROL_LIMITE = 5.0  # pontos percentuais


def _ultimo(d: pd.DataFrame) -> pd.DataFrame:
    return d.sort_values("ano").groupby(["codigo", "indicador"]).last().reset_index()


def _minmax(x: pd.Series) -> pd.Series:
    return (x - x.min()) / (x.max() - x.min())


def painel_encargos(codigos, enc: pd.DataFrame, wgi: pd.DataFrame, ambiente: pd.Series | None = None) -> pd.DataFrame:
    p = pd.DataFrame(index=pd.Index(sorted(codigos), name="codigo"))
    t = enc[enc.bloco == "trabalho"]
    t = t.pivot_table(index=["codigo", "ano"], columns="indicador", values="valor").reset_index()
    t = t.dropna(subset=["T_2000"]).sort_values("ano").groupby("codigo").last()
    p["trabalho_pib"] = t["T_2000"] + t.get("T_3000", 0).fillna(0)
    p["ano_trabalho"] = t["ano"]
    # τ efetivo (alíquota de imputação): contribuições sociais + folha ÷ renda do trabalho (OIT), no mesmo ano
    rt = enc[enc.bloco == "renda_trabalho"].set_index(["codigo", "ano"])["valor"]
    if len(rt):
        chave = list(zip(p.index, p["ano_trabalho"].fillna(-1).astype(int)))
        p["renda_trabalho_pib"] = [rt.get(k, np.nan) for k in chave]
        p["tau_efetivo"] = p["trabalho_pib"] / p["renda_trabalho_pib"]
    a = _ultimo(enc[enc.bloco == "automacao"]).pivot(index="codigo", columns="indicador", values="valor")
    p["emtr_maquinas"], p["emtr_software"], p["emtr_composto"] = a.get("TAN"), a.get("AWS"), a.get("COMPOSITE")
    p["automacao_emtr"] = p[["emtr_maquinas", "emtr_software"]].mean(axis=1, skipna=False)
    if "tau_efetivo" in p:
        # assimetria direta, em pontos percentuais: carga sobre o trabalho − carga sobre a máquina e o software
        p["assimetria_pp"] = 100 * p["tau_efetivo"] - p["automacao_emtr"]
    e = _ultimo(enc[enc.bloco == "ambiente"]).set_index("codigo")
    p["eps"], p["ano_eps"] = e["valor"], e["ano"]
    r = wgi[wgi.indicador == "GOV_WGI_RQ.SC"].sort_values("ano").groupby("codigo").last()
    p["wgi_rq"] = r["valor"]

    p["trabalho"] = _minmax(p["trabalho_pib"])
    p["automacao"] = _minmax(p["automacao_emtr"])
    p["ambiente_eps"] = p["eps"] / 6
    p["ambiente"] = ambiente.reindex(p.index) if ambiente is not None else p["ambiente_eps"]
    p["regulacao"] = p["wgi_rq"] / 100  # referência, fora do IE
    p["n_blocos"] = p[list(BLOCOS)].notna().sum(axis=1)
    p["ie"] = p[list(BLOCOS)].mean(axis=1).where(p["n_blocos"] >= MIN_BLOCOS)
    p["favorecimento_maquina"] = p["trabalho"] - p["automacao"]
    if "assimetria_pp" in p:
        a = p["assimetria_pp"]
        p["farol_automacao"] = np.select([a > FAROL_LIMITE, a < -FAROL_LIMITE, a.notna()],
                                         ["máquina favorecida", "trabalho favorecido", "isonomia"], default="n/d")
    for c in ("ano_trabalho", "ano_eps"):
        p[c] = p[c].astype("Int64")
    return p.round(4).reset_index()


def matriz_encargos(p: pd.DataFrame, bilateral: pd.DataFrame) -> pd.DataFrame:
    k = p.set_index("codigo")
    pares = pd.MultiIndex.from_product([k.index, k.index], names=["pais_a", "pais_b"]).to_frame(index=False)
    pares = pares[pares.pais_a != pares.pais_b]
    A, B = k.reindex(pares.pais_a), k.reindex(pares.pais_b)
    m = pares.copy()
    for c in ("ie", "favorecimento_maquina"):
        m[f"{c}_a"], m[f"{c}_b"] = A[c].to_numpy(), B[c].to_numpy()
    m["ivat_encargos"] = m["ie_a"] / m["ie_b"] - 1
    m["gap_automacao"] = m["favorecimento_maquina_b"] - m["favorecimento_maquina_a"]
    for bl in BLOCOS:
        m[f"dif_{bl}"] = A[bl].to_numpy() - B[bl].to_numpy()  # > 0: A tem mais encargo que B no bloco
    imp = bilateral.groupby(["codigo", "parceiro"])["imgr_musd"].sum().rename("imgr_a_de_b_musd")
    m = m.join(imp, on=["pais_a", "pais_b"])
    return m.round(4).sort_values(["pais_a", "pais_b"])
