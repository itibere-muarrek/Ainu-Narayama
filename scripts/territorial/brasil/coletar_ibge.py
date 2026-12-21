"""
Base Territorial do AINU — Brasil, municípios: coleta no IBGE (API SIDRA v3), dados realizados.

Tabelas:
  9514  Censo 2022: população residente por sexo e idade simples (total por idade; mulheres de 15 a 49 em faixas de 5 anos)
  2612  Registro Civil: nascidos vivos por idade da mãe e lugar de residência da mãe, 2022 a 2025
  2654  Registro Civil: óbitos por lugar de residência, 2022 a 2025
  5938  PIB dos Municípios: valor adicionado por atividade (agropecuária, indústria, serviços, administração pública), 2021 (último ano publicado por município)
Grava em data/territorial/bra/raw/ (um CSV por tabela, consultas por estado, com cache em .cache/).
Uso: python scripts/territorial/brasil/coletar_ibge.py
"""

import json
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
SAIDA = RAIZ / "data" / "territorial" / "bra" / "raw"
CACHE = SAIDA / ".cache"
API = "https://servicodados.ibge.gov.br/api/v3/agregados"
UFS = [11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53]
MAE = {5370: "<15", 5414: "15-19", 5376: "20-24", 5382: "25-29", 5388: "30-34", 5394: "35-39", 5400: "40-44", 5406: "45-49", 5412: "50+", 5413: "ign"}
MULHER_FX = {93086: "15-19", 93087: "20-24"}  # completado abaixo pelos metadados


def baixar(url: str, nome: str):
    arq = CACHE / nome
    if arq.exists():
        return json.loads(arq.read_text(encoding="utf-8"))
    for tent in range(5):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                d = json.load(r)
            arq.write_text(json.dumps(d), encoding="utf-8"); time.sleep(0.4)
            return d
        except Exception as e:  # rede instável: tenta de novo
            print("  nova tentativa", tent + 1, nome, e, flush=True); time.sleep(5 * (tent + 1))
    raise RuntimeError(f"falhou: {url}")


def linhas(d) -> list[dict]:
    """Achata a resposta da API v3: uma linha por localidade, período e combinação de categorias."""
    out = []
    for var in d:
        for res in var["resultados"]:
            cid = {c["id"]: list(c["categoria"].keys())[0] for c in res["classificacoes"]}
            for s in res["series"]:
                for per, v in s["serie"].items():
                    out.append({"cod_mun": s["localidade"]["id"], "municipio": s["localidade"]["nome"], "variavel": var["id"], "periodo": per,
                                **{f"cat_{k}": int(i) for k, i in cid.items()}, "valor": None if v in ("-", "...", "X", "..") else float(v)})
    return out


def meta(t):
    return json.load(urllib.request.urlopen(f"{API}/{t}/metadados", timeout=60))


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    m = meta(9514); idade = next(c for c in m["classificacoes"] if c["id"] == 287)["categorias"]; sexo = next(c for c in m["classificacoes"] if c["id"] == 2)["categorias"]
    simples = [c["id"] for c in idade if c["nome"].endswith((" ano", " anos", "mais")) and " a " not in c["nome"] and "Menos de 1 mês" != c["nome"] and "mês" not in c["nome"] and "meses" not in c["nome"]]
    assert len(simples) == 101, len(simples)  # menos de 1 ano, 1 a 99 e 100 ou mais
    faixas = {c["id"]: c["nome"].replace(" anos", "").replace(" a ", "-") for c in idade if c["nome"] in [f"{a} a {a + 4} anos" for a in range(15, 50, 5)]}
    mulher = next(c["id"] for c in sexo if c["nome"] == "Mulheres")
    tabelas = {"pop_idade_2022": [], "mulheres_15_49_2022": [], "nascidos_mae_2022_2025": [], "obitos_2022_2025": [], "pib_va_2021": []}
    for uf in UFS:
        loc = f"localidades=N6[N3[{uf}]]"
        print("UF", uf, flush=True)
        tabelas["pop_idade_2022"] += linhas(baixar(f"{API}/9514/periodos/2022/variaveis/93?{loc}&classificacao=287[{','.join(map(str, simples))}]|2[6794]|286[113635]", f"9514_tot_{uf}.json"))
        tabelas["mulheres_15_49_2022"] += linhas(baixar(f"{API}/9514/periodos/2022/variaveis/93?{loc}&classificacao=287[{','.join(map(str, faixas))}]|2[{mulher}]|286[113635]", f"9514_mul_{uf}.json"))
        tabelas["nascidos_mae_2022_2025"] += linhas(baixar(f"{API}/2612/periodos/2022|2023|2024|2025/variaveis/218?{loc}&classificacao=240[{','.join(map(str, MAE))}]", f"2612_{uf}.json"))
        tabelas["obitos_2022_2025"] += linhas(baixar(f"{API}/2654/periodos/2022|2023|2024|2025/variaveis/343?{loc}", f"2654_{uf}.json"))
        # PIB dos Municípios: o valor adicionado por atividade, por município, está publicado até 2021 (2022 e 2023 aparecem como "...")
        for r in baixar(f"https://apisidra.ibge.gov.br/values/t/5938/n6/in%20n3%20{uf}/v/37,498,513,517,6575,525/p/2021", f"5938_2021_{uf}.json")[1:]:
            tabelas["pib_va_2021"].append({"cod_mun": r["D1C"], "municipio": r["D1N"], "variavel": int(r["D2C"]), "periodo": 2021,
                                           "valor": None if r["V"] in ("-", "...", "X", "..") else float(r["V"])})
    for nome, rows in tabelas.items():
        df = pd.DataFrame(rows); df.to_csv(SAIDA / f"{nome}.csv", index=False)
        print(nome, len(df), "linhas,", df.cod_mun.nunique(), "municípios", flush=True)
    (SAIDA / "faixas.json").write_text(json.dumps({"mulheres": {str(k): v for k, v in faixas.items()}, "mae": {str(k): v for k, v in MAE.items()}}, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
