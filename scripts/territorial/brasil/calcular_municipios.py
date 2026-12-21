"""
Base Territorial do AINU — Brasil: indicadores por município, a partir dos dados coletados (coletar_ibge.py e coletar_comex.py).

Por município (5.570):
  população 2022 e cortes do Brasil no N* (registro único): Pop_Base (0 a d anos) e Pop_Topo (a anos ou mais);
  nascimentos e óbitos 2022 a 2025 (residência); TFT 2022 = 5 × Σ nascimentos da faixa ÷ mulheres da faixa (Censo 2022),
  com os nascimentos de mães com menos de 15 anos na faixa 15-19, de 50 ou mais na faixa 45-49 e os de idade ignorada
  repartidos na proporção das faixas; NGII_Obs 2022 = (Pop_Base ÷ Pop_Topo) × (nascimentos ÷ óbitos);
  vocação: participação no valor adicionado de 2021 (último ano publicado por atividade e município) (agropecuária, indústria, serviços, administração pública) e quociente
  locacional frente ao Brasil (QL = participação no município ÷ participação no Brasil); 1º setor se QL da agropecuária ≥ LIMIAR,
  2º se QL da indústria ≥ LIMIAR, ambos se os dois, 3º se nenhum;
  exportações 2025 por setor do IVAT (US$ FOB), a parte delas nos 7 setores e o setor do IVAT principal (se ≥ 10% do total).
Grava data/territorial/bra/municipios.csv.
Uso: python scripts/territorial/brasil/calcular_municipios.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
from src.registro_n import carregar  # noqa: E402

RAW = RAIZ / "data" / "territorial" / "bra" / "raw"
SAIDA = RAIZ / "data" / "territorial" / "bra" / "municipios.csv"
LIMIAR_QL = 1.2
FX = ["15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49"]


def main() -> None:
    bra = next(p for p in carregar()["paises"] if p["iso"] == "BRA"); d_max, a_min = bra["cortes"]["descendentes_ate"], bra["cortes"]["ascendentes_desde"]
    ler = lambda n: pd.read_csv(RAW / f"{n}.csv", dtype={"cod_mun": str})
    # população por idade simples (categoria 287 -> idade)
    pop = ler("pop_idade_2022"); import json, urllib.request
    m = json.load(urllib.request.urlopen("https://servicodados.ibge.gov.br/api/v3/agregados/9514/metadados", timeout=60))
    nomes = {c["id"]: c["nome"] for c in next(c for c in m["classificacoes"] if c["id"] == 287)["categorias"]}
    idade = lambda nm: 0 if nm.startswith("Menos") else int(nm.split()[0])
    pop["idade"] = pop["cat_287"].map(lambda i: idade(nomes[i]))
    base = pop[pop.idade <= d_max].groupby("cod_mun").valor.sum(); topo = pop[pop.idade >= a_min].groupby("cod_mun").valor.sum()
    tot = pop.groupby("cod_mun").valor.sum(); nome = pop.groupby("cod_mun").municipio.first()
    # mulheres por faixa
    mul = ler("mulheres_15_49_2022"); mul["fx"] = mul["cat_287"].map(lambda i: nomes[i].replace(" anos", "").replace(" a ", "-"))
    W = mul.pivot_table(index="cod_mun", columns="fx", values="valor", aggfunc="sum")[FX]
    # nascimentos por faixa da mãe
    nas = ler("nascidos_mae_2022_2025"); fx = json.loads((RAW / "faixas.json").read_text(encoding="utf-8"))["mae"]
    nas["fx"] = nas["cat_240"].astype(str).map(fx)
    nas["fx"] = nas["fx"].replace({"<15": "15-19", "50+": "45-49"})
    N = nas.pivot_table(index=["cod_mun", "periodo"], columns="fx", values="valor", aggfunc="sum").fillna(0)
    ign = N.pop("ign") if "ign" in N else 0
    N = N[FX]; N = N.add(N.div(N.sum(axis=1).replace(0, np.nan), axis=0).fillna(0).mul(ign, axis=0))
    nasc_ano = N.sum(axis=1).unstack("periodo")
    n22 = N.xs(2022, level="periodo") if 2022 in N.index.get_level_values(1) else N.xs("2022", level="periodo")
    tft = (5 * n22.div(W.reindex(n22.index)).replace([np.inf], np.nan)).sum(axis=1, min_count=7)
    obi = ler("obitos_2022_2025").pivot_table(index="cod_mun", columns="periodo", values="valor", aggfunc="sum")
    # valor adicionado 2023
    va = ler("pib_va_2021").pivot_table(index="cod_mun", columns="variavel", values="valor", aggfunc="sum")
    va.columns = va.columns.astype(int).map({37: "pib", 498: "va", 513: "va_agro", 517: "va_ind", 6575: "va_serv", 525: "va_adm"})
    for k in ("agro", "ind", "serv", "adm"): va[f"part_{k}"] = va[f"va_{k}"] / va["va"]
    br = {k: va[f"va_{k}"].sum() / va["va"].sum() for k in ("agro", "ind", "serv", "adm")}
    for k in ("agro", "ind"): va[f"ql_{k}"] = va[f"part_{k}"] / br[k]
    voc = np.select([(va.ql_agro >= LIMIAR_QL) & (va.ql_ind >= LIMIAR_QL), va.ql_agro >= LIMIAR_QL, va.ql_ind >= LIMIAR_QL], ["ambos", "1º setor", "2º setor"], "3º setor")
    va["vocacao"] = voc
    # exportações 2025
    ex = pd.read_csv(RAW / "exportacoes_municipio_sh4_2025.csv", dtype={"cod_mun": str, "sh4": str})
    exs = ex.pivot_table(index="cod_mun", columns="setor_ivat", values="fob_usd", aggfunc="sum").fillna(0)
    exs.columns = [f"exp_{c}" for c in exs.columns]; exs["exp_total"] = exs.sum(axis=1)
    ivat = [c for c in exs.columns if c.startswith("exp_G")]
    exs["parte_exp_7_setores_ivat"] = (exs[ivat].sum(axis=1) / exs["exp_total"]).round(3)
    # setor principal do IVAT só quando ele responde por pelo menos 10% das exportações do município
    exs["setor_ivat_principal"] = exs[ivat].idxmax(axis=1).str.replace("exp_", "").where(exs[ivat].max(axis=1) >= 0.10 * exs["exp_total"])
    # montagem
    out = pd.DataFrame({"municipio": nome, "uf": nome.str[-2:], "pop_2022": tot, f"pop_base_0_{d_max}": base, f"pop_topo_{a_min}_mais": topo})
    for a in sorted(nasc_ano.columns): out[f"nascidos_{a}"] = nasc_ano[a].round(0)
    for a in sorted(obi.columns): out[f"obitos_{a}"] = obi[a]
    out["tft_2022"] = tft.round(3)
    out["ngii_obs_2022"] = (out[f"pop_base_0_{d_max}"] / out[f"pop_topo_{a_min}_mais"] * out["nascidos_2022"] / out["obitos_2022"]).round(4)
    out["nascidos_var_2022_2025_pct"] = ((out["nascidos_2025"] / out["nascidos_2022"] - 1) * 100).round(1)
    out = out.join(va[["pib", "va", "part_agro", "part_ind", "part_serv", "part_adm", "ql_agro", "ql_ind", "vocacao"]].round(4)).join(exs.round(0))
    out["exp_total"] = out["exp_total"].fillna(0)
    out.index.name = "cod_mun"; SAIDA.parent.mkdir(parents=True, exist_ok=True); out.to_csv(SAIDA)
    nac_tft = 5 * (N.xs(2022, level="periodo").sum() / W.sum()).sum()
    print(f"{len(out)} municípios · cortes BR 0-{d_max} / {a_min}+ · TFT 2022 Brasil (Registro Civil × Censo) {nac_tft:.2f}")
    print("vocação:", out.vocacao.value_counts().to_dict())
    print("NGII_Obs 2022 Brasil:", round(base.sum() / topo.sum() * out.nascidos_2022.sum() / out.obitos_2022.sum(), 4))


if __name__ == "__main__":
    main()
