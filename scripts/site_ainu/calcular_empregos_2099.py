"""
Pessoas ocupadas em 2099 nos dois cenários do quadro "Circularidade" da home (Tendência e 2,1 filhos em 25 anos).

Mesma conta da linha B2.1 da tabela Tendência × Meta (Paper 3, ciclos_empregos.py): população por idade de src/projecao.py
(ONU WPP 2024) × taxa de emprego por idade da OIT (ILOSTAT, EMP_DWAP_SEX_AGE_RT_A, ambos os sexos, último ano com todas as
faixas de 5 anos), constante no tempo. Os arquivos da OIT ficam fora do repositório, na pasta Dados_brutos/OIT_ILOSTAT do Paper 3.

Rodar da raiz do repositório:  python scripts/site_ainu/calcular_empregos_2099.py   (os valores vão à mão para N3 em montar_home.py)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src import projecao as P  # noqa: E402

ILO = Path.home() / "Documents" / "i'M thinker" / "Papers" / "Paper 3 NTA" / "Dados_brutos" / "OIT_ILOSTAT"
BANDAS = [(a, a + 4) for a in range(15, 65, 5)]


def taxas(iso: str):
    d = pd.read_csv(ILO / f"ilo_{iso}_EMP_DWAP_SEX_AGE_RT_A.csv", encoding="utf-8-sig")
    pre = "Age (5-year bands): "
    d = d[(d["sex.label"] == "Total") & d["classif1.label"].str.startswith(pre)].copy()
    d["faixa"] = d["classif1.label"].str[len(pre):]
    precisa = {f"{a}-{b}" for a, b in BANDAS} | {"65+"}
    ano, fonte, g = max(((a, f, g) for (a, f), g in d.groupby(["time", "source.label"]) if precisa <= set(g["faixa"])), key=lambda x: x[0])
    t = dict(zip(g["faixa"], g["obs_value"] / 100))
    v = np.zeros(101)
    for a, b in BANDAS:
        v[a:b + 1] = t[f"{a}-{b}"]
    v[65:] = t["65+"]
    return v, f"{fonte}, {ano}"


def ocupados(iso: str):
    v, fonte = taxas(iso)
    tot = lambda r, ano: float((r.pop.sum(axis=0)[:, ano - 2024] * v).sum()) / 1000  # milhões
    base, meta = P.projetar(iso), P.projetar(iso, P.trajetoria_tfr(iso, 2.1, 25))
    return {"2024": tot(base, 2024), "2099 tendência": tot(base, 2099), "2099 com 2,1": tot(meta, 2099), "fonte": fonte}


if __name__ == "__main__":
    for iso in ("ITA", "KOR", "JPN", "CRI"):
        print(iso, {k: round(x, 3) if isinstance(x, float) else x for k, x in ocupados(iso).items()})
