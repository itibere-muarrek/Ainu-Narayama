"""L com T (3-30-300), calculado em paralelo ao L "4 de 5" de src/l_territorial.py (que fica intacto).

    L_i = (G × A × D × T_i × (1 − R))^(1/5), piso 0,05 por componente
    T_i = T_b do centro urbano i (Grande Cidade: >= 500 mil hab. e >= 800 hab./km²), C internacional
          (decisão do autor 16/12); T = 1 fora das Grandes Cidades
    L_nacional = Σ w_i · L_i, w_i = população da unidade ÷ população nacional 2020

G, A, D e 1 − R são nacionais (data/ivat/processed/l_territorial.csv); T vem de
data/glocalizacao_urbana/t_internacional_2020.csv. Saída: data/glocalizacao_urbana/l_com_t_2020.csv.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PISO = 0.05
NACIONAIS = ["G", "A", "D", "um_menos_R"]


def l_unidade(nac: pd.Series, t: float) -> float:
    v = np.clip(np.array([nac[c] for c in NACIONAIS] + [t], dtype=float), PISO, 1)
    return float(np.exp(np.log(v).mean()))


def calcular(lt: pd.DataFrame, tc: pd.DataFrame, pop: pd.DataFrame) -> pd.DataFrame:
    lt, pop = lt.set_index("codigo"), pop.set_index("codigo")
    linhas = []
    for cod, g in tc.groupby("pais"):
        nac, pn = lt.loc[cod], float(pop.loc[cod, "pop_2020"])
        w = g["pop_2020"] / pn
        l_i = g["T_b"].apply(lambda t: l_unidade(nac, t))
        l_resto = l_unidade(nac, 1.0)
        s = float(w.sum())
        linhas.append({
            "codigo": cod,
            "grandes_cidades": len(g),
            "pop_grandes_cidades_pct": round(100 * s, 2),
            "T_mediana": round(float(g["T_b"].median()), 4),
            "T_ponderado_nacional": round(float((w * g["T_b"]).sum() + (1 - s)), 4),
            "L_4de5_atual": nac["L_unico"],
            "L_fora_grandes_cidades": round(l_resto, 4),
            "L_grandes_cidades_pond": round(float((w * l_i).sum() / s), 4),
            "L_nacional_com_T": round(float((w * l_i).sum() + (1 - s) * l_resto), 4),
        })
    return pd.DataFrame(linhas)


def main():
    lt = pd.read_csv(RAIZ / "data/ivat/processed/l_territorial.csv")
    tc = pd.read_csv(RAIZ / "data/glocalizacao_urbana/t_internacional_2020.csv")
    pop = pd.read_csv(RAIZ / "data/glocalizacao_urbana/pop_nacional_2020.csv")
    out = calcular(lt, tc, pop)
    out.to_csv(RAIZ / "data/glocalizacao_urbana/l_com_t_2020.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
