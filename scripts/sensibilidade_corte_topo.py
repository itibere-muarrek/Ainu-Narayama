"""Sensibilidade do N*_Obs ao corte etário da Pop_Topo (proxy P2, opção 1: só sensibilidade).

Não fixa limiar, não muda perfil, não muda o N*_Obs publicado. Desloca o corte inferior da Pop_Topo de cada país
(src.config.PAISES[...]["pop_topo_min"]) em δ anos e recalcula N* = √(NGII_Obs × Fator_Geracional), com
NGII_Obs = (Pop_Base / Pop_Topo) × (Nasc / Mort). Só a Pop_Topo muda; Pop_Base, nascimentos, mortes e TFR ficam.
Fonte: UN WPP 2024, variante média, população por idade simples de 2024 (data/raw/_cache/proj.csv.gz).
Confere: δ = 0 reproduz o N*_Obs de data/processed/n_index_2024.csv.
Saída: docs/privado/sensibilidade_corte_topo.csv e .md (interno).
Uso: python scripts/sensibilidade_corte_topo.py
"""
from __future__ import annotations

import gzip
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src.config import PAISES  # noqa: E402
from src.indices import classificar_zona_5  # noqa: E402

DELTAS = list(range(-3, 6))


def main():
    idx = pd.read_csv(RAIZ / "data" / "processed" / "n_index_2024.csv").set_index("codigo")
    with gzip.open(RAIZ / "data" / "raw" / "_cache" / "proj.csv.gz", "rt", encoding="utf-8-sig") as f:
        partes = [c[c["ISO3_code"].isin(PAISES) & (c["Time"] == 2024) & (c["Variant"] == "Medium")]
                  for c in pd.read_csv(f, usecols=["ISO3_code", "Variant", "Time", "AgeGrpStart", "PopTotal"], chunksize=500_000, low_memory=False)]
    pop = pd.concat(partes)
    linhas = []
    for cod, r in idx.iterrows():
        if pd.isna(r["n_estrela"]):
            continue
        d = pop[pop["ISO3_code"] == cod]
        cut = PAISES[cod]["pop_topo_min"]
        topo0 = d[d["AgeGrpStart"] >= cut]["PopTotal"].sum()
        for dl in DELTAS:
            topo = d[d["AgeGrpStart"] >= cut + dl]["PopTotal"].sum()
            n = r["n_estrela"] * np.sqrt(topo0 / topo)
            linhas.append({"codigo": cod, "corte_topo": cut, "delta": dl, "corte_novo": cut + dl, "n_estrela": round(float(n), 4),
                           "zona": classificar_zona_5(float(n) ** 2)})
    df = pd.DataFrame(linhas)
    base = df[df["delta"] == 0].set_index("codigo")
    maxdif = (base["n_estrela"] - idx.loc[base.index, "n_estrela"]).abs().max()
    assert maxdif < 6e-4, maxdif
    out = RAIZ / "docs" / "privado"
    df.to_csv(out / "sensibilidade_corte_topo.csv", index=False, encoding="utf-8-sig")
    larg = df.pivot(index="codigo", columns="delta", values="n_estrela")
    zon = df.pivot(index="codigo", columns="delta", values="zona")
    mud = {dl: int((zon[dl] != zon[0]).sum()) for dl in DELTAS}
    rho = {dl: float(larg[0].rank().corr(larg[dl].rank())) for dl in DELTAS}
    L = ["# Sensibilidade do N*_Obs ao corte da Pop_Topo (P2, opção 1)", "",
         "Só sensibilidade: sem limiar, sem mudança de perfil, N*_Obs publicado intacto. Só a Pop_Topo muda (corte do país + δ anos); UN WPP 2024, 2024, variante média.",
         f"Conferência: δ = 0 reproduz o N*_Obs publicado (diferença máxima {maxdif:.5f}). Países: {len(larg)}.", "",
         "| δ (anos) | países que mudam de zona | Spearman do ranking vs δ=0 | N* mediano |", "|---|---|---|---|"]
    for dl in DELTAS:
        L.append(f"| {dl:+d} | {mud[dl]} | {rho[dl]:.3f} | {larg[dl].median():.3f} |")
    L += ["", "## N* por país", "", "| País | corte | " + " | ".join(f"{d:+d}" for d in DELTAS) + " |", "|---|---|" + "---|" * len(DELTAS)]
    for cod in larg.index:
        L.append(f"| {cod} | {PAISES[cod]['pop_topo_min']} | " + " | ".join(f"{larg.loc[cod, d]:.3f}" for d in DELTAS) + " |")
    L += ["", "## Mudanças de zona (δ ≠ 0)", ""]
    for cod in larg.index:
        mm = [f"{d:+d}: {zon.loc[cod, d].split(' (')[0]}" for d in DELTAS if zon.loc[cod, d] != zon.loc[cod, 0]]
        if mm:
            L.append(f"- {cod} (base {zon.loc[cod, 0].split(' (')[0]}): " + "; ".join(mm))
    (out / "sensibilidade_corte_topo.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:16]))


if __name__ == "__main__":
    main()
