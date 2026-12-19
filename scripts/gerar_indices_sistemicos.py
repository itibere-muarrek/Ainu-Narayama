"""
Gera data/processed/indices_sistemicos_2024.csv e docs/indices_sistemicos.md: Fator_Alocativo líquido, Fator L, λ (proxy) e EIS.

Entradas: data/raw/nta_transferencias_ihc.csv (NTA), data/raw/wdi_glocalizacao.csv (Banco Mundial), data/processed/n_index_2024.csv (N*_Obs e farol por proxy).
Nada aqui altera o N*_Obs nem o farol publicados: são colunas à parte, para comparação (teste F7/F8 do PQDF-N*).

EIS = [I_HC(0-25)/C(65+)] × L × 1/(1+λ), com as definições de src/nta_transferencias.py e src/glocalizacao.py.
Regimes do EIS na tese: > 0,12 equilíbrio sustentável; 0,08–0,12 tensão moderada; 0,04–0,08 alerta crítico; ≤ 0,04 colapso avançado.
Uso: python scripts/gerar_indices_sistemicos.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from src.glocalizacao import fator_l, lambda_proxy  # noqa: E402
from src.indices import classificar_farol_alocativo  # noqa: E402
from src.nta_transferencias import fator_alocativo_liquido, investimento_sobre_consumo, paises  # noqa: E402

SAIDA = RAIZ / "data" / "processed" / "indices_sistemicos_2024.csv"


def regime_eis(eis):
    if eis is None or pd.isna(eis):
        return None
    if eis > 0.12:
        return "Equilíbrio sustentável"
    if eis > 0.08:
        return "Tensão moderada"
    if eis > 0.04:
        return "Alerta crítico"
    return "Colapso avançado"


def calcular() -> pd.DataFrame:
    n = pd.read_csv(RAIZ / "data" / "processed" / "n_index_2024.csv").set_index("codigo")
    linhas = []
    for iso in sorted(n.index):
        f = fator_alocativo_liquido(iso) or {}
        i = investimento_sobre_consumo(iso) or {}
        L, lam = fator_l(iso), lambda_proxy(iso)
        eis = i["ihc_sobre_c65"] * L / (1 + lam) if i and L is not None and lam is not None else None
        fa_liq = f.get("fa_liq")
        linhas.append({
            "codigo": iso, "n_estrela": n.loc[iso, "n_estrela"],
            "fa_farol": n.loc[iso, "fator_alocativo"], "farol": n.loc[iso, "farol"],  # Farol publicado: C(0-25)/C(65+), definição de 19/12/2026
            "fa_liquido": fa_liq, "farol_liquido": classificar_farol_alocativo(fa_liq) if fa_liq is not None else None,
            "fa_beneficios": f.get("fa_ben"), "ano_transferencias": f.get("ano_tg"),
            "ihc_sobre_c65": i.get("ihc_sobre_c65"), "ano_ihc": i.get("ano_ihc"),
            "L": L, "lambda": lam, "EIS": eis, "regime_EIS": regime_eis(eis)})
    return pd.DataFrame(linhas).set_index("codigo")


if __name__ == "__main__":
    df = calcular()
    df.round(4).to_csv(SAIDA)
    print(df.round(3).to_string())
    print(f"[ok] {SAIDA}")
