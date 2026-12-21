"""
Base Territorial do AINU — Brasil: polos de um setor por região geográfica imediata (IBGE, 2017).

Emprego: Cadastro Central de Empresas 2024 (IBGE, tabela 9528), pessoal ocupado total por município nas divisões da CNAE do setor
(padrão: 14 Confecção de vestuário e 15 Couro e calçados, setor G2 do IVAT) e no total. Região imediata: API de localidades do IBGE.
Por região: emprego no setor, parte do setor no emprego total e quociente locacional frente ao Brasil; população 2022;
TFT 2022 e 2000 da área (nascimentos e mulheres somados), Fator Geracional (TFT 2022 ÷ TFT 2000, a geração anterior com dado
municipal oficial), NGII_Obs 2022 e N* = √(NGII_Obs × Fator Geracional); nascimentos 2022→2025; exportações G2 2025.
Grava data/territorial/bra/polos_<setor>.csv.
Uso: python scripts/territorial/brasil/polos_setor.py
"""

import json
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
from src.registro_n import carregar  # noqa: E402

RAW = RAIZ / "data" / "territorial" / "bra" / "raw"; CACHE = RAW / ".cache"
UFS = [11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53]
SETOR = {"nome": "calcados_vestuario", "cnae": {116985: "14 Vestuário", 116994: "15 Couro e calçados"}, "ivat": "G2_vestuario"}
TOTAL = 117897
FX = ["15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49"]


def get(url, nome):
    arq = CACHE / nome
    if not arq.exists():
        for t in range(5):
            try:
                arq.write_text(urllib.request.urlopen(url, timeout=300).read().decode("utf-8"), encoding="utf-8"); break
            except Exception as e:
                print("  nova tentativa", nome, e, flush=True); time.sleep(5 * (t + 1))
        time.sleep(0.4)
    return json.loads(arq.read_text(encoding="utf-8"))


def emprego() -> pd.DataFrame:
    cats = ",".join(map(str, [TOTAL, *SETOR["cnae"]])); rows = []
    for uf in UFS:
        d = get(f"https://apisidra.ibge.gov.br/values/t/9528/n6/in%20n3%20{uf}/v/707/p/2024/c12762/{cats}", f"9528_2024_{uf}.json")
        k = {v: c for c, v in d[0].items()}
        for r in d[1:]:
            rows.append({"cod_mun": r["D1C"], "cnae": int(r[k["Classificação Nacional de Atividades Econômicas (CNAE 2.0) (Código)"]]),
                         "po": 0.0 if r["V"] in ("-", "...", "X") else float(r["V"])})
    e = pd.DataFrame(rows).pivot_table(index="cod_mun", columns="cnae", values="po", aggfunc="sum").fillna(0)
    out = pd.DataFrame({"emprego_total": e[TOTAL], "emprego_setor": e[list(SETOR["cnae"])].sum(axis=1)})
    for c, n in SETOR["cnae"].items(): out[f"emprego_{n.split()[0]}"] = e[c]
    return out


def main() -> None:
    bra = next(p for p in carregar()["paises"] if p["iso"] == "BRA"); d_max, a_min = bra["cortes"]["descendentes_ate"], bra["cortes"]["ascendentes_desde"]
    mun = pd.read_csv(RAIZ / "data" / "territorial" / "bra" / "municipios.csv", dtype={"cod_mun": str}).set_index("cod_mun")
    loc = get("https://servicodados.ibge.gov.br/api/v1/localidades/municipios", "localidades_municipios.json")
    ri = pd.DataFrame([{"cod_mun": str(m["id"]), "regiao_imediata": m["regiao-imediata"]["nome"] + " - " + m["regiao-imediata"]["regiao-intermediaria"]["UF"]["sigla"],
                        "cod_ri": m["regiao-imediata"]["id"]} for m in loc]).set_index("cod_mun")
    emp = emprego()
    # nascimentos por faixa (2022) e mulheres por faixa (Censo 2022), por município, para somar por área
    ler = lambda n: pd.read_csv(RAW / f"{n}.csv", dtype={"cod_mun": str})
    fxm = json.loads((RAW / "faixas.json").read_text(encoding="utf-8"))
    nas = ler("nascidos_mae_2022_2025"); nas = nas[nas.periodo == 2022].copy(); nas["fx"] = nas["cat_240"].astype(str).map(fxm["mae"]).replace({"<15": "15-19", "50+": "45-49"})
    N = nas.pivot_table(index="cod_mun", columns="fx", values="valor", aggfunc="sum").fillna(0)
    ign = N.pop("ign"); N = N[FX]; N = N.add(N.div(N.sum(axis=1).replace(0, np.nan), axis=0).fillna(0).mul(ign, axis=0))
    mul = ler("mulheres_15_49_2022"); mul["fx"] = mul["cat_287"].astype(str).map(fxm["mulheres"])
    W = mul.pivot_table(index="cod_mun", columns="fx", values="valor", aggfunc="sum")[FX]
    # Censo 2000: mulheres e mulheres com filho nascido vivo nos 12 meses, por faixa (cache de tft_2000.py)
    r00 = []
    F00 = {104541: "15-19", 104544: "20-24", 104545: "25-29", 104546: "30-34", 104547: "35-39", 104548: "40-44", 104549: "45-49"}
    for uf in UFS:
        d = json.loads((CACHE / f"2582_{uf}.json").read_text(encoding="utf-8")); k = {v: c for c, v in d[0].items()}
        for r in d[1:]:
            r00.append({"cod_mun": r["D1C"], "cat": int(r[k["Mulheres de 10 anos e mais de idade (Código)"]]), "fx": F00[int(r[k["Grupos de idade das mulheres (Código)"]])],
                        "v": 0.0 if r["V"] in ("-", "...", "X") else float(r["V"])})
    c00 = pd.DataFrame(r00).pivot_table(index=["cod_mun", "fx"], columns="cat", values="v", aggfunc="sum")
    B00, W00 = c00[105175].unstack("fx")[FX], c00[104579].unstack("fx")[FX]
    # área = região imediata
    base = mun.join(ri).join(emp)
    g = base.groupby("regiao_imediata")
    area = pd.DataFrame({"municipios": g.size(), "pop_2022": g.pop_2022.sum(), "emprego_total": g.emprego_total.sum(), "emprego_setor": g.emprego_setor.sum(),
                         **{c: g[c].sum() for c in base.columns if c.startswith("emprego_") and c not in ("emprego_total", "emprego_setor")},
                         "exp_setor_usd": g[f"exp_{SETOR['ivat']}"].sum(), "nascidos_2022": g.nascidos_2022.sum(), "nascidos_2025": g.nascidos_2025.sum(),
                         "obitos_2022": g.obitos_2022.sum(), "pop_base": g[f"pop_base_0_{d_max}"].sum(), "pop_topo": g[f"pop_topo_{a_min}_mais"].sum()})
    soma = lambda df: df.join(ri).groupby("regiao_imediata")[FX].sum()
    area["tft_2022"] = (5 * soma(N) / soma(W)).sum(axis=1)
    area["tft_2000"] = (5 * soma(B00) / soma(W00)).sum(axis=1)   # municípios criados depois de 2000 entram pela área de que faziam parte
    area["fator_geracional"] = area.tft_2022 / area.tft_2000
    area["ngii_obs_2022"] = area.pop_base / area.pop_topo * area.nascidos_2022 / area.obitos_2022
    area["n_estrela"] = np.sqrt(area.ngii_obs_2022 * area.fator_geracional)
    area["nascidos_var_2022_2025_pct"] = (area.nascidos_2025 / area.nascidos_2022 - 1) * 100
    area["parte_setor_emprego"] = area.emprego_setor / area.emprego_total
    area["ql_setor"] = area.parte_setor_emprego / (area.emprego_setor.sum() / area.emprego_total.sum())
    sede = base.sort_values("emprego_setor", ascending=False).groupby("regiao_imediata").municipio.apply(lambda s: ", ".join(s.head(3)))
    area["principais_municipios_do_setor"] = sede
    area = area.sort_values("emprego_setor", ascending=False)
    saida = RAIZ / "data" / "territorial" / "bra" / f"polos_{SETOR['nome']}.csv"; area.round(4).to_csv(saida)
    br = area.sum()
    print(f"{len(area)} regiões imediatas · emprego no setor (2024): {br.emprego_setor:,.0f} · N* Brasil por esta via: "
          f"{np.sqrt(br.pop_base / br.pop_topo * br.nascidos_2022 / br.obitos_2022 * (5 * soma(N).sum() / soma(W).sum()).sum() / (5 * soma(B00).sum() / soma(W00).sum()).sum()):.2f}")


if __name__ == "__main__":
    main()
