"""
Base Territorial do AINU — Brasil: fecundidade total de 2000 por município, Censo 2000 (IBGE, tabela 2582).

TFT 2000 = 5 × Σ (mulheres da faixa que tiveram filho nascido vivo nos 12 meses anteriores ao Censo ÷ mulheres da faixa), 15 a 49 anos.
Taxa direta do Censo (um nascimento por mulher no período). Municípios criados depois de 2000 ficam sem valor.
Grava data/territorial/bra/raw/tft_2000.csv.
"""
import json, time, urllib.request
from pathlib import Path
import pandas as pd
RAIZ = Path(__file__).resolve().parents[3]; RAW = RAIZ / "data" / "territorial" / "bra" / "raw"; CACHE = RAW / ".cache"
UFS = [11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53]
FX = {104541: "15-19", 104544: "20-24", 104545: "25-29", 104546: "30-34", 104547: "35-39", 104548: "40-44", 104549: "45-49"}
rows = []
for uf in UFS:
    arq = CACHE / f"2582_{uf}.json"
    if not arq.exists():
        u = f"https://apisidra.ibge.gov.br/values/t/2582/n6/in%20n3%20{uf}/v/694/p/2000/c12238/104579,105175/c1/0/c12293/0/c12232/{','.join(map(str, FX))}"
        arq.write_text(urllib.request.urlopen(u, timeout=300).read().decode("utf-8"), encoding="utf-8"); time.sleep(0.5)
    d = json.loads(arq.read_text(encoding="utf-8"))
    cab = d[0]; chave = {v: k for k, v in cab.items()}
    for r in d[1:]:
        rows.append({"cod_mun": r["D1C"], "cat": int(r[chave["Mulheres de 10 anos e mais de idade (Código)"]]), "fx": FX[int(r[chave["Grupos de idade das mulheres (Código)"]])],
                     "valor": None if r["V"] in ("-", "...", "X") else float(r["V"])})
    print("UF", uf, len(rows), flush=True)
df = pd.DataFrame(rows).fillna({"valor": 0})
p = df.pivot_table(index=["cod_mun", "fx"], columns="cat", values="valor", aggfunc="sum")
asfr = (p[105175] / p[104579]).unstack("fx")
tft = (5 * asfr.sum(axis=1, min_count=7)).rename("tft_2000")
tft.to_frame().to_csv(RAW / "tft_2000.csv")
tot = p.groupby(level="fx").sum(); print(f"{len(tft)} municípios; TFT 2000 Brasil (Censo, direta): {5 * (tot[105175] / tot[104579]).sum():.2f}")
